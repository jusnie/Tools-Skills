/** @type {import('next').NextConfig} */
const nextConfig = {
  // The sandbox preview serves the dev server from a proxied *.e2b.app host,
  // so allow that origin for dev assets and HMR.
  allowedDevOrigins: ["*.e2b.app", "localhost", "127.0.0.1"],
};

export default nextConfig;
