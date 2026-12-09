// UI text. The Luganda strings are DRAFTS and must be reviewed by native speakers.
import type { Lang, Mood } from "./types";

export const MOODS: { key: Mood; emoji: string; score: number; lg: string; en: string }[] = [
  { key: "great", emoji: "😄", score: 5, lg: "Bulungi nnyo", en: "Great" },
  { key: "good", emoji: "🙂", score: 4, lg: "Bulungi", en: "Good" },
  { key: "okay", emoji: "😐", score: 3, lg: "Si bubi", en: "Okay" },
  { key: "low", emoji: "😔", score: 2, lg: "Siri bulungi", en: "Low" },
  { key: "very_low", emoji: "😢", score: 1, lg: "Ndi bubi nnyo", en: "Very low" },
];

export const STARTERS: { lg: string; en: string }[] = [
  { lg: "Simanyi kyakola, mpulira ennaku", en: "I don't know what to do, I feel sad" },
  { lg: "Sisobola kwebaka bulungi", en: "I can't sleep well" },
  { lg: "Nneeraliikirira nnyo", en: "I worry a lot" },
  { lg: "Mpulira nga ndi bw'omu", en: "I feel alone" },
  { lg: "Nnina situleesi ku mulimu", en: "I'm stressed at work" },
];

const dict = {
  getHelp: { lg: "Funa obuyambi kati", en: "Get help now" },
  welcomeTitle: { lg: "Tukusanyukidde ku Wummula", en: "Welcome to Wummula" },
  welcomeSub: {
    lg: "Ekifo ekikkakkamu okwogera ku ngeri gy'owuliramu, mu Luganda.",
    en: "A calm place to talk about how you feel, in Luganda.",
  },
  aiNote: {
    lg: "Wummula kya AI. Si muntu, era si musawo. Tekisobola kuyamba mu bigwa bitalaze.",
    en: "Wummula is an AI. It is not a person or a professional, and it is not an emergency service.",
  },
  understand: { lg: "Ntegedde", en: "I understand" },
  start: { lg: "Tandika okwogera", en: "Start chatting" },
  moodTitle: { lg: "Owulira otya leero?", en: "How are you feeling today?" },
  skip: { lg: "Buuka", en: "Skip" },
  chatPlaceholder: { lg: "Wandiika wano…", en: "Type here…" },
  send: { lg: "Weereza", en: "Send" },
  startersTitle: { lg: "Oyinza okutandika na:", en: "You could start with:" },
  replyLangNote: { lg: "Wummula addamu mu Luganda.", en: "Wummula replies in Luganda." },
  errorMsg: {
    lg: "Tetusobodde kutuuka ku Wummula kati. Kebera intaneti yo ogezeeko nate.",
    en: "We couldn't reach Wummula right now. Check your connection and try again.",
  },
  retry: { lg: "Gezaako nate", en: "Try again" },
  notAlone: { lg: "Toli wekka. Waliwo abantu abayinza okukuyamba kati.", en: "You are not alone. There are people who can help you right now." },
  supportTitle: { lg: "Obuyambi buliwo", en: "Support is available" },
  call: { lg: "Kuba", en: "Call" },
  notVerified: { lg: "TEKINNAKAKASIBWA (PLACEHOLDER)", en: "NOT VERIFIED — placeholder" },
  emergencyLine: {
    lg: "Bw'oba oli mu kabi kati kati, genda mu ddwaliro eriri okumpi.",
    en: "If you are in immediate danger, go to the nearest hospital.",
  },
  resourcesError: { lg: "Tetusobodde kufuna nnamba.", en: "Couldn't load the contacts." },
  close: { lg: "Ggalawo", en: "Close" },
  reflect: { lg: "Wandiika ebirowoozo", en: "Save a reflection" },
  reflectTitle: { lg: "Wandiika ku lunaku lwo", en: "A short reflection" },
  reflectHint: {
    lg: "Kino kiterekebwa ku ssimu yo yokka, tekiweerezebwa wala.",
    en: "This is saved only on this device. It is never sent anywhere.",
  },
  notePlaceholder: { lg: "Ekyo ky'oyagala okujjukira (si kya buwaze)…", en: "Anything you want to remember (optional)…" },
  save: { lg: "Tereka", en: "Save" },
  cancel: { lg: "Sazaamu", en: "Cancel" },
  navChat: { lg: "Okwogera", en: "Chat" },
  navJournal: { lg: "Ebyange", en: "Journal" },
  navAbout: { lg: "Ebikwata ku", en: "About" },
  journalTitle: { lg: "Ebyange", en: "My journal" },
  journalEmpty: { lg: "Tonnaba kuwandiika kintu.", en: "No entries yet." },
  moodOverTime: { lg: "Engeri gy'obadde owuliramu", en: "Your mood over time" },
  deleteAll: { lg: "Sangula ebyange byonna", en: "Delete all my data" },
  deleteConfirm: {
    lg: "Ddala oyagala okusangula ebyo byonna ebiri ku ssimu eno?",
    en: "Delete all your Wummula data on this device? This cannot be undone.",
  },
  deleted: { lg: "Byonna bisanguddwa.", en: "All data deleted." },
  noMood: { lg: "Tewali", en: "No mood" },
  newChat: { lg: "Tandika buggya", en: "New chat" },
} satisfies Record<string, Record<Lang, string>>;

export type TextKey = keyof typeof dict;

export function t(key: TextKey, lang: Lang): string {
  return dict[key][lang];
}
