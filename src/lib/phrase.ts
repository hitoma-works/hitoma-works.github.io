import { loadDefaultJapaneseParser } from 'budoux';

const parser = loadDefaultJapaneseParser();

/** 日本語の文を文節に分ける（BudouX）。例：「スマートフォン向けアプリを企画」→［スマートフォン向けアプリを, 企画］ */
export const phrases = (text: string): string[] => parser.parse(text);
