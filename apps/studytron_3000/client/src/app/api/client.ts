import { invoke, isTauri } from '@tauri-apps/api/core';
import createClient from 'openapi-fetch';

import type { components, paths } from './schema';

const DEFAULT_API_BASE_URL: string =
  import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000';

/**
 * Where the local-server lives. `export let` on purpose: inside the desktop app the port is
 * only known at runtime, so `initApi()` replaces it before the first render. ES live bindings
 * make every importer see the new value, so call sites keep using `api` and `API_BASE_URL`.
 */
export let API_BASE_URL: string = DEFAULT_API_BASE_URL;

/**
 * Typed fetch client generated from the server's OpenAPI schema.
 * Every path, parameter and response body is checked against `schema.d.ts`,
 * which is regenerated with `npm run generate:types`.
 */
export let api = createClient<paths>({ baseUrl: API_BASE_URL });

/**
 * Resolves the API URL once, before the app renders. In the desktop app the Rust side picks a
 * free port and answers the `get_api_base_url` command; in a plain browser (`./run.sh`) there
 * is no Tauri, so `VITE_API_BASE_URL` (or the default) stays. Never rejects: if the command
 * fails, the fallback is kept and the app still opens.
 */
export async function initApi(): Promise<void> {
  if (!isTauri()) return;

  try {
    API_BASE_URL = await invoke<string>('get_api_base_url');
    api = createClient<paths>({ baseUrl: API_BASE_URL });
  } catch (error) {
    console.error('Could not get the API URL from the desktop app', error);
  }
}

export type CourseBundle = components['schemas']['CourseBundle'];
export type Course = components['schemas']['Course'];
export type Module = components['schemas']['Module'];
export type Topic = components['schemas']['Topic'];
export type TopicMeta = components['schemas']['TopicMeta'];
export type TopicStatus = TopicMeta['status'];
export type Subtopic = components['schemas']['Subtopic'];
export type Lesson = components['schemas']['Lesson'];
export type ExerciseSet = components['schemas']['ExerciseSet'];
export type Attempt = components['schemas']['Attempt'];
export type Job = components['schemas']['Job'];
export type JobKind = components['schemas']['JobKind'];
export type JobStatus = components['schemas']['JobStatus'];
export type Settings = components['schemas']['SettingsResponse'];
export type SettingsUpdate = components['schemas']['SettingsUpdate'];
export type AgentId = Settings['agent'];
export type AgentInfo = components['schemas']['AgentInfo'];
export type AgentCheck = components['schemas']['AgentCheck'];
export type PendingDecision = components['schemas']['PendingDecision'];

export class ApiError extends Error {
  readonly status: number;

  constructor(status: number, message: string) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
  }
}
