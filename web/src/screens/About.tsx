import { useEffect, useState } from "react";
import { fetchResources } from "../api";
import SupportCard from "../components/SupportCard";
import type { Lang, Resource } from "../types";

// Safety & About content. Luganda text is a DRAFT for native-speaker review.
const SECTIONS: { title: Record<Lang, string>; body: Record<Lang, string[]> }[] = [
  {
    title: { lg: "Oyogera ne AI", en: "You are talking to an AI" },
    body: {
      lg: [
        "Wummula kompyuta (AI) eddamu, si muntu. Tewali musawo oba omukugu asoma oba akebera by'addamu nga tebinnaweerezebwa.",
        "Ebiddibwamu biyinza okubaamu ensobi. Bw'oba tokakasa, buuza omusawo oba omuntu gw'weesiga.",
      ],
      en: [
        "Wummula is an AI program, not a person. No doctor, counsellor or other professional reads or checks its replies before you see them.",
        "Replies can be wrong or unhelpful. If something doesn't feel right, check with a health worker or someone you trust.",
      ],
    },
  },
  {
    title: { lg: "Si magezi ga busawo", en: "Not medical advice" },
    body: {
      lg: ["Wummula tekebera ndwadde era tekuwa ddagala. Kya kukuwuliriza n'okukuwa amagezi amatono ag'awamu."],
      en: [
        "Wummula does not diagnose any condition and does not recommend medication. It offers a listening space and general, self-help style suggestions only. It is not a replacement for a professional.",
      ],
    },
  },
  {
    title: { lg: "Si kifo kya bigwa bitalaze", en: "Not an emergency service" },
    body: {
      lg: ["Wummula tesobola kuweereza muntu kukuyamba. Bw'oba oli mu kabi kati kati, genda mu ddwaliro eriri okumpi oba kubira ennamba z'obuyambi wammanga."],
      en: [
        "Wummula cannot send anyone to help you and cannot contact anyone for you. If you or someone else is in immediate danger, go to the nearest hospital or health centre, or call one of the contacts below.",
      ],
    },
  },
  {
    title: { lg: "Engeri gye tulabamu obuzibu obw'amaanyi", en: "How crisis detection works (and its limits)" },
    body: {
      lg: [
        "Buli bubaka bukeberebwa mu ngeri bbiri: olukalala lw'ebigambo, n'oluvannyuma AI ebuulira obanga obubaka bulaga akabi. Bwe bulaga akabi, tukulaga ennamba z'obuyambi.",
        "Enkola eno esobola okusubwa obubaka obumu. Tegyesigibwa ddala.",
      ],
      en: [
        "Every message is checked in two ways. First, it is compared with a list of Luganda words and phrases that can signal danger. If none match, the Sunflower AI model is asked whether the message shows a high risk. If that check fails or gives an unclear answer, Wummula assumes it might be serious and shows support contacts.",
        "This system can and will miss things — people express pain in many ways, and the word list and AI are both imperfect. Never rely on Wummula to notice that you need help: please reach out directly.",
      ],
    },
  },
  {
    title: { lg: "Obukuumi bw'ebyo by'owandiika", en: "Your privacy" },
    body: {
      lg: [
        "Tetuterekera bubaka bwo ku seva. Ebyo by'owandiika mu 'Ebyange' bisigala ku ssimu yo yokka, era osobola okubisangula byonna.",
      ],
      en: [
        "Chats are not stored or logged by Wummula's server by default. Each message is sent to the server and to Sunbird AI's Sunflower model to produce a reply, and the hosting provider may keep basic technical request records (not message content).",
        "Your journal stays only in this browser on this device. It is never sent to the server. You can erase it at any time with 'Delete all my data' on the journal page.",
      ],
    },
  },
  {
    title: { lg: "Engeri Wummula gye yazimbibwamu", en: "How Wummula was built" },
    body: {
      lg: [
        "Wummula ekozesa Sunflower-14B okuva mu Sunbird AI okutegeera n'okuwandiika Oluganda, n'ebibuuzo n'okuddamu okw'abakugu mu Lungereza (CounselChat) okufuna amagezi.",
      ],
      en: [
        "Language: Sunflower-14B, a model by Sunbird AI built for Ugandan languages, reads your Luganda message and writes the reply.",
        "Knowledge: your message is translated to English and matched (using TF-IDF text similarity) against a public collection of questions answered by licensed counsellors (CounselChat). The closest answers guide the reply. If nothing is close enough, Wummula simply listens and asks you to share more instead of guessing.",
        "Safety: two-layer crisis detection (keyword list + AI classifier, failing safe), rules that forbid harmful content in replies, and a final check on every reply.",
      ],
    },
  },
];

export default function About({ lang }: { lang: Lang }) {
  const [resources, setResources] = useState<Resource[]>([]);
  const [error, setError] = useState(false);
  useEffect(() => {
    fetchResources().then(setResources).catch(() => setError(true));
  }, []);

  return (
    <main className="mx-auto w-full max-w-2xl flex-1 space-y-5 px-4 py-6">
      <h1 className="text-2xl font-extrabold">{lang === "lg" ? "Obukuumi & Ebikwata ku Wummula" : "Safety & About"}</h1>
      {SECTIONS.map((s) => (
        <section key={s.title.en} className="rounded-3xl bg-white p-5 shadow-sm">
          <h2 className="text-lg font-extrabold text-forest">{s.title[lang]}</h2>
          {s.body[lang].map((p) => (
            <p key={p} className="mt-2 leading-relaxed">{p}</p>
          ))}
        </section>
      ))}
      <section>
        <h2 className="mb-3 text-lg font-extrabold">{lang === "lg" ? "Ky'okukola mu bigwa bitalaze" : "What to do in an emergency"}</h2>
        <SupportCard resources={resources} lang={lang} error={error} />
      </section>
    </main>
  );
}
