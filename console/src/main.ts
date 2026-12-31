// SPDX-License-Identifier: MIT
import { provideZonelessChangeDetection } from "@angular/core";
import { bootstrapApplication } from "@angular/platform-browser";
import { OpsConsole } from "./app/app";

bootstrapApplication(OpsConsole, { providers: [provideZonelessChangeDetection()] }).catch((err) =>
  console.error(err),
);
