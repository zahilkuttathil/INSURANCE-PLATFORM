import { setupServer } from 'msw/node';
import { handlers } from './mock-server';
export const server = setupServer(...handlers);
