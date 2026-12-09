import { useCallback, useState } from "react";
import BottomNav, { type Tab } from "./components/BottomNav";
import Header from "./components/Header";
import ResourcesSheet from "./components/ResourcesSheet";
import About from "./screens/About";
import Chat from "./screens/Chat";
import Journal from "./screens/Journal";
import MoodCheckIn from "./screens/MoodCheckIn";
import Welcome from "./screens/Welcome";
import { getAck, getLang, setAck, setLang as storeLang } from "./storage";
import type { Lang, Mood } from "./types";

type Stage = "welcome" | "mood" | "app";

export default function App() {
  const [lang, setLangState] = useState<Lang>(getLang);
  const [acknowledged, setAcknowledged] = useState(getAck);
  const [stage, setStage] = useState<Stage>("welcome");
  const [tab, setTab] = useState<Tab>("chat");
  const [mood, setMood] = useState<Mood | null>(null);
  const [helpOpen, setHelpOpen] = useState(false);
  const [chatKey, setChatKey] = useState(0);
  const closeHelp = useCallback(() => setHelpOpen(false), []);

  const setLang = (l: Lang) => {
    setLangState(l);
    storeLang(l);
    document.documentElement.lang = l;
  };

  return (
    <div className="flex min-h-full flex-col">
      <Header lang={lang} onLang={setLang} onHelp={() => setHelpOpen(true)} />

      {stage === "welcome" && (
        <Welcome
          lang={lang}
          acknowledged={acknowledged}
          onStart={() => {
            setAck();
            setAcknowledged(true);
            setStage("mood");
          }}
        />
      )}

      {stage === "mood" && (
        <MoodCheckIn
          lang={lang}
          onPick={(m) => {
            setMood(m);
            setStage("app");
            setTab("chat");
          }}
        />
      )}

      {stage === "app" && (
        <>
          {/* Chat stays mounted while browsing other tabs so the conversation isn't lost. */}
          <div className={tab === "chat" ? "flex flex-1 flex-col" : "hidden"}>
            <Chat
              key={chatKey}
              lang={lang}
              mood={mood}
              onSavedReflection={() => setTab("journal")}
              onNewChat={() => {
                setChatKey((k) => k + 1);
                setStage("mood");
              }}
            />
          </div>
          {tab === "journal" && <Journal lang={lang} onDeleted={() => setAcknowledged(false)} />}
          {tab === "about" && <About lang={lang} />}
          <BottomNav tab={tab} lang={lang} onTab={setTab} />
        </>
      )}

      {helpOpen && <ResourcesSheet lang={lang} onClose={closeHelp} />}
    </div>
  );
}
