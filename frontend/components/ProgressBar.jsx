"use client";
export default function ProgressBar({
  percent = 0,
  stage = "idle",
  message = "",
}) {
  return (
    <div className="w-full bg-gray-200 rounded">
      <div
        className="bg-blue-600 text-xs text-white py-1 text-center rounded"
        style={{ width: `${percent}%` }}
      >
        {stage}: {message} ({percent.toFixed(1)}%)
      </div>
    </div>
  );
}
