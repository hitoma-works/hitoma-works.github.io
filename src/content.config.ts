import { defineCollection } from 'astro:content';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';

// アプリ 1 つ = src/content/apps/<slug>/ のフォルダ 1 つ。
//   index.md    紹介（frontmatter ＋ 本文は特長の箇条書き）
//   privacy.md  プライバシーポリシーの本文
//   support.md  サポート（よくある質問・問い合わせ）の本文
//   privacy.en.md / support.en.md  英語版（任意。App Store の英語の掲載用。あるアプリだけ /apps/<slug>/en/… を作る）
// <slug> がそのまま URL になる（/apps/<slug>/）。

const apps = defineCollection({
  loader: glob({
    base: './src/content/apps',
    pattern: '*/index.md',
    generateId: ({ entry }) => entry.split('/')[0]!,
  }),
  schema: ({ image }) =>
    z.object({
      name: z.string(),
      /** 英語のアプリ名（英語版のページの見出し。英語版の md があるアプリだけ要る） */
      nameEn: z.string().optional(),
      /** 副題（名前の後ろに小さく出す。例：ベストショットだけ残す写真整理）。無ければ出さない */
      subtitle: z.string().optional(),
      /** 検索結果に出る紹介ページの題名（後ろに屋号が付く）。無ければ名前（と副題）。見出しは変わらない */
      seoTitle: z.string().optional(),
      /** 一言（カードと紹介ページの見出しの下） */
      tagline: z.string(),
      /** 説明（カードの本文と、紹介ページの meta description） */
      description: z.string(),
      platforms: z.array(z.enum(['Android', 'iOS'])).min(1),
      /** 空なら「準備中」のボタンになる */
      storeLinks: z
        .object({
          googlePlay: z.url().optional(),
          appStore: z.url().optional(),
        })
        .default({}),
      /** 画面の画像（src は md からの相対パス）。空なら枠だけ出す */
      screenshots: z.array(z.object({ src: image(), alt: z.string() })).default([]),
      /** 紹介動画（YouTube の URL）。プライバシー強化モードで埋め込む */
      video: z.object({ url: z.url(), alt: z.string() }).optional(),
      /** 対応 OS などの一文（ダウンロードの下に出す） */
      requirements: z.string().optional(),
      /** 商標の表記など（ページの下に小さく出す） */
      notice: z.string().optional(),
      privacyEstablished: z.coerce.date(),
      privacyUpdated: z.coerce.date(),
      /** 帯の色（トップのアプリの段とアプリのページの上）。無ければ pink */
      color: z.enum(['pink', 'mint', 'apricot']).default('pink'),
      /** 音のチップの文言（例：フルボイス、ぷくの声）。無ければ出さない */
      voice: z.string().optional(),
      /** 仕様（アプリのページの液晶パネル。例：{ label: 収録, value: 約 3,600 語 }）。無ければパネルを出さない */
      specs: z.array(z.object({ label: z.string(), value: z.string() })).optional(),
      /** よくある質問（アプリのページの「特長」の下に出し、FAQPage の構造化データにもする）。
       *  人が ChatGPT などに聞きそうな形の質問にする（2026-12-21 Ko「足して」）。無ければ出さない */
      faq: z.array(z.object({ q: z.string(), a: z.string() })).optional(),
      /** 一覧の並び順（小さい順） */
      order: z.number().default(100),
      /** true ならサイトに出さない（一覧・紹介・ポリシー・サポート・サイトマップのどれも作らない）。md は残しておける */
      hidden: z.boolean().default(false),
    }),
});

const appDocs = defineCollection({
  loader: glob({
    base: './src/content/apps',
    pattern: '*/{privacy,support,privacy.en,support.en}.md',
    // id は <slug>/privacy、<slug>/privacy.en の形（拡張子 .md だけを外す）
    generateId: ({ entry }) => entry.replace(/\.md$/, ''),
  }),
  schema: z.object({
    /** meta description */
    description: z.string(),
  }),
});

export const collections = { apps, appDocs };
