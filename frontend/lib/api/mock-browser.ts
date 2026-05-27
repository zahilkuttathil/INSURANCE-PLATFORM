import { setupWorker } from 'msw/browser';
import { handlers } from './mock-server';
export const worker = setupWorker(...handlers);
