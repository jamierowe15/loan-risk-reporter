// SPDX-License-Identifier: MIT
// Loan Risk Reporter - Azure landing zone
//
//   App Service (Linux container)  -> Risk API, system-assigned managed identity
//   Azure SQL Database             -> loan risk tables (Entra ID-only authentication)
//   Storage account (ADLS Gen2)    -> landing / curated zones for vendor files
//   Data Factory                   -> copies landing -> curated on a schedule
//   Key Vault (RBAC)               -> application secrets (JWT signing key)
//   Log Analytics + App Insights   -> logs, metrics, availability tests
//
// Validated on every CI run with `az bicep build`. Deploy with:
//   az deployment group create -g <rg> -f infra/azure/main.bicep -p infra/azure/main.parameters.json

targetScope = 'resourceGroup'

@description('Short prefix for resource names (3-11 lowercase letters/digits).')
@minLength(3)
@maxLength(11)
param prefix string = 'lrr'

@description('Azure region.')
param location string = resourceGroup().location

@allowed(['dev', 'test', 'prod'])
param environment string = 'dev'

@description('Container image for the Risk API.')
param apiImage string = 'ghcr.io/jamierowe15/loan-risk-reporter:latest'

@description('Object ID of the Entra ID group that administers Azure SQL.')
param sqlAdminGroupObjectId string

@description('Display name of that Entra ID group.')
param sqlAdminGroupName string = 'lrr-sql-admins'

var suffix = uniqueString(resourceGroup().id)
var name = '${prefix}-${environment}'
var tags = {
  application: 'loan-risk-reporter'
  environment: environment
  'data-classification': 'confidential'
  'business-criticality': 'tier-1'
}

// ---------------------------------------------------------------- observability
resource logs 'Microsoft.OperationalInsights/workspaces@2023-09-01' = {
  name: '${name}-logs'
  location: location
  tags: tags
  properties: {
    sku: { name: 'PerGB2018' }
    retentionInDays: 30
  }
}

resource appInsights 'Microsoft.Insights/components@2020-02-02' = {
  name: '${name}-ai'
  location: location
  tags: tags
  kind: 'web'
  properties: {
    Application_Type: 'web'
    WorkspaceResourceId: logs.id
  }
}

// ---------------------------------------------------------------- secrets
resource vault 'Microsoft.KeyVault/vaults@2023-07-01' = {
  name: '${prefix}kv${take(suffix, 8)}'
  location: location
  tags: tags
  properties: {
    tenantId: subscription().tenantId
    sku: { family: 'A', name: 'standard' }
    enableRbacAuthorization: true
    enableSoftDelete: true
    softDeleteRetentionInDays: 30
    enablePurgeProtection: true
    publicNetworkAccess: 'Enabled'
  }
}

// ---------------------------------------------------------------- data
resource sql 'Microsoft.Sql/servers@2021-11-01' = {
  name: '${name}-sql-${take(suffix, 6)}'
  location: location
  tags: tags
  properties: {
    minimalTlsVersion: '1.2'
    publicNetworkAccess: 'Enabled'
    administrators: {
      administratorType: 'ActiveDirectory'
      azureADOnlyAuthentication: true
      login: sqlAdminGroupName
      sid: sqlAdminGroupObjectId
      tenantId: subscription().tenantId
      principalType: 'Group'
    }
  }
}

resource sqlDb 'Microsoft.Sql/servers/databases@2021-11-01' = {
  parent: sql
  name: 'loanrisk'
  location: location
  tags: tags
  sku: { name: 'GP_S_Gen5_1', tier: 'GeneralPurpose' }
  properties: {
    autoPauseDelay: 60
    minCapacity: json('0.5')
    zoneRedundant: false
    requestedBackupStorageRedundancy: 'Geo'
  }
}

resource sqlBackupPolicy 'Microsoft.Sql/servers/databases/backupShortTermRetentionPolicies@2021-11-01' = {
  parent: sqlDb
  name: 'default'
  properties: {
    retentionDays: 14 // point-in-time restore window
  }
}

resource lake 'Microsoft.Storage/storageAccounts@2023-05-01' = {
  name: '${prefix}lake${take(suffix, 8)}'
  location: location
  tags: tags
  kind: 'StorageV2'
  sku: { name: 'Standard_ZRS' }
  properties: {
    isHnsEnabled: true // ADLS Gen2
    minimumTlsVersion: 'TLS1_2'
    allowBlobPublicAccess: false
    supportsHttpsTrafficOnly: true
    isSftpEnabled: false
  }
}

resource blob 'Microsoft.Storage/storageAccounts/blobServices@2023-05-01' = {
  parent: lake
  name: 'default'
  properties: {
    deleteRetentionPolicy: { enabled: true, days: 14 }
    containerDeleteRetentionPolicy: { enabled: true, days: 14 }
  }
}

resource zones 'Microsoft.Storage/storageAccounts/blobServices/containers@2023-05-01' = [
  for zone in ['landing', 'curated', 'quarantine']: {
    parent: blob
    name: zone
    properties: { publicAccess: 'None' }
  }
]

// ---------------------------------------------------------------- integration
resource adf 'Microsoft.DataFactory/factories@2018-06-01' = {
  name: '${name}-adf-${take(suffix, 6)}'
  location: location
  tags: tags
  identity: { type: 'SystemAssigned' }
  properties: {}
}

resource adfLake 'Microsoft.DataFactory/factories/linkedservices@2018-06-01' = {
  parent: adf
  name: 'LakeStorage'
  properties: {
    type: 'AzureBlobFS'
    typeProperties: { url: lake.properties.primaryEndpoints.dfs }
  }
}

resource dsLanding 'Microsoft.DataFactory/factories/datasets@2018-06-01' = {
  parent: adf
  name: 'LandingLoans'
  properties: {
    type: 'DelimitedText'
    linkedServiceName: { referenceName: adfLake.name, type: 'LinkedServiceReference' }
    typeProperties: {
      location: { type: 'AzureBlobFSLocation', fileSystem: 'landing', fileName: 'loans.csv' }
      columnDelimiter: ','
      firstRowAsHeader: true
    }
  }
}

resource dsCurated 'Microsoft.DataFactory/factories/datasets@2018-06-01' = {
  parent: adf
  name: 'CuratedLoans'
  properties: {
    type: 'Parquet'
    linkedServiceName: { referenceName: adfLake.name, type: 'LinkedServiceReference' }
    typeProperties: {
      location: { type: 'AzureBlobFSLocation', fileSystem: 'curated', folderPath: 'loans' }
    }
  }
}

resource pipeline 'Microsoft.DataFactory/factories/pipelines@2018-06-01' = {
  parent: adf
  name: 'LandingToCurated'
  properties: {
    activities: [
      {
        name: 'CopyLoans'
        type: 'Copy'
        policy: { retry: 2, retryIntervalInSeconds: 60, timeout: '0.01:00:00' }
        inputs: [{ referenceName: dsLanding.name, type: 'DatasetReference' }]
        outputs: [{ referenceName: dsCurated.name, type: 'DatasetReference' }]
        typeProperties: {
          source: { type: 'DelimitedTextSource' }
          sink: { type: 'ParquetSink' }
        }
      }
    ]
  }
}

// ---------------------------------------------------------------- compute
resource plan 'Microsoft.Web/serverfarms@2024-04-01' = {
  name: '${name}-plan'
  location: location
  tags: tags
  kind: 'linux'
  sku: { name: environment == 'prod' ? 'P1v3' : 'B1', capacity: environment == 'prod' ? 2 : 1 }
  properties: { reserved: true }
}

resource api 'Microsoft.Web/sites@2024-04-01' = {
  name: '${name}-api-${take(suffix, 6)}'
  location: location
  tags: tags
  kind: 'app,linux,container'
  identity: { type: 'SystemAssigned' }
  properties: {
    serverFarmId: plan.id
    httpsOnly: true
    siteConfig: {
      linuxFxVersion: 'DOCKER|${apiImage}'
      alwaysOn: true
      ftpsState: 'Disabled'
      minTlsVersion: '1.2'
      healthCheckPath: '/ready'
      appSettings: [
        { name: 'APP_ENV', value: environment == 'prod' ? 'production' : environment }
        { name: 'WEBSITES_PORT', value: '8000' }
        { name: 'AUTH_DEV_LOGIN', value: environment == 'prod' ? '0' : '1' }
        { name: 'JWT_SECRET', value: '@Microsoft.KeyVault(VaultName=${vault.name};SecretName=jwt-secret)' }
        { name: 'APPLICATIONINSIGHTS_CONNECTION_STRING', value: appInsights.properties.ConnectionString }
      ]
    }
  }
}

// API identity may read secrets
resource kvSecretsUser 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  name: guid(vault.id, api.id, 'kv-secrets-user')
  scope: vault
  properties: {
    roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', '4633458b-17de-408a-b874-0445c86b69e6')
    principalId: api.identity.principalId
    principalType: 'ServicePrincipal'
  }
}

// Data Factory may read and write the lake
resource adfLakeContributor 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  name: guid(lake.id, adf.id, 'blob-contributor')
  scope: lake
  properties: {
    roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', 'ba92f5b4-2d11-453d-a403-e96b0029c9fe')
    principalId: adf.identity.principalId
    principalType: 'ServicePrincipal'
  }
}

resource apiDiagnostics 'Microsoft.Insights/diagnosticSettings@2021-05-01-preview' = {
  name: 'to-log-analytics'
  scope: api
  properties: {
    workspaceId: logs.id
    logs: [
      { category: 'AppServiceHTTPLogs', enabled: true }
      { category: 'AppServiceConsoleLogs', enabled: true }
    ]
    metrics: [{ category: 'AllMetrics', enabled: true }]
  }
}

output apiUrl string = 'https://${api.properties.defaultHostName}'
output sqlServer string = sql.properties.fullyQualifiedDomainName
output lakeDfsEndpoint string = lake.properties.primaryEndpoints.dfs
output dataFactory string = adf.name
