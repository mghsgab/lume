export default function Sparkle({ size = 20, className = "" }) {
  return (
    <svg className={`sparkle ${className}`} width={size} height={size} viewBox="0 0 64 64" aria-hidden="true">
      <path fill="currentColor" d="M32 2C34 22 42 30 62 32 42 34 34 42 32 62 30 42 22 34 2 32 22 30 30 22 32 2Z" />
    </svg>
  );
}
