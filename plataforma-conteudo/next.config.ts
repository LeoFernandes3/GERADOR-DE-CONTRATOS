import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  experimental: {
    // Roteiros com material pesado (PDF/frames de vídeo) chegam em base64.
    serverActions: { bodySizeLimit: "25mb" },
  },
};

export default nextConfig;
