export default function TypingIndicator({ label }: { label: string }) {
  return (
    <div className="flex" role="status" aria-label={label}>
      <div className="flex gap-1.5 rounded-3xl rounded-bl-md bg-white px-4 py-3.5 shadow-sm">
        {[0, 1, 2].map((i) => (
          <span key={i} className="typing-dot h-2 w-2 rounded-full bg-terracotta" style={{ animationDelay: `${i * 0.15}s` }} />
        ))}
      </div>
    </div>
  );
}
