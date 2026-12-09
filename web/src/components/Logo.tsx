export default function Logo({ size = 36 }: { size?: number }) {
  return (
    <span className="inline-flex items-center gap-2">
      <svg width={size} height={size} viewBox="0 0 64 64" aria-hidden="true">
        <rect width="64" height="64" rx="18" fill="#F3E6D3" />
        <path d="M14 38a18 18 0 0 1 36 0z" fill="#D9734E" />
        <path d="M10 44c6-4 10-4 16 0s10 4 16 0 10-4 12-2" fill="none" stroke="#6E9A72" strokeWidth="4" strokeLinecap="round" />
      </svg>
      <span className="text-xl font-extrabold tracking-tight text-ink">Wummula</span>
    </span>
  );
}
