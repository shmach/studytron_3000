export function ProgressBar({ percent }: { percent: number }) {
  return (
    <div
      className="bg-muted h-2 w-full overflow-hidden rounded-full"
      role="progressbar"
      aria-valuenow={percent}
      aria-valuemin={0}
      aria-valuemax={100}
    >
      <div
        className="h-full bg-linear-to-r from-cyan-400 via-blue-500 to-violet-500 transition-all"
        style={{ width: `${percent}%` }}
      />
    </div>
  );
}
