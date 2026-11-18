import { ImageResponse } from "next/og";

export const size = {
  width: 32,
  height: 32,
};
export const contentType = "image/png";

export default function Icon() {
  return new ImageResponse(
    (
      <div
        style={{
          width: "100%",
          height: "100%",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          background: "linear-gradient(135deg, #0284c7 0%, #2563eb 50%, #7c3aed 100%)",
          borderRadius: 8,
          position: "relative",
        }}
      >
        <span
          style={{
            color: "white",
            fontSize: 22,
            fontWeight: 900,
            fontFamily: "sans-serif",
            marginTop: -2,
          }}
        >
          T
        </span>
        <div
          style={{
            position: "absolute",
            top: 2,
            right: 3,
            width: 5,
            height: 5,
            borderRadius: "50%",
            backgroundColor: "#facc15",
          }}
        />
      </div>
    ),
    {
      ...size,
    }
  );
}
