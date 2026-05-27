import '@testing-library/jest-dom';
import 'whatwg-fetch';
import { ReadableStream } from 'node:stream/web';
import { TextEncoder, TextDecoder } from 'node:util';
Object.defineProperty(window, 'matchMedia', { writable: true, value: (query: string) => ({ matches: false, media: query, onchange: null, addListener: () => undefined, removeListener: () => undefined, addEventListener: () => undefined, removeEventListener: () => undefined, dispatchEvent: () => false }) });
window.confirm = () => true;
Object.assign(global, { ReadableStream, TextEncoder, TextDecoder });
