/** @type {import('next').NextConfig} */
const DEFAULT_API_URL = 'http://127.0.0.1:8011';

function resolveApiBaseUrl() {
  const candidate = (process.env.NEXT_PUBLIC_API_URL || '').trim();
  if (!candidate) {
    return DEFAULT_API_URL;
  }

  const normalized = candidate.replace(/\/+$/, '');
  try {
    const parsed = new URL(normalized);
    if (parsed.protocol === 'http:' || parsed.protocol === 'https:') {
      return parsed.toString().replace(/\/+$/, '');
    }
  } catch {
    // Fall back to default if the environment variable is malformed
  }

  return DEFAULT_API_URL;
}

const apiBaseUrl = resolveApiBaseUrl();

const nextConfig = {
  reactStrictMode: true,
  images: {
    domains: ['localhost'],
  },
  async rewrites() {
    return [
      {
        source: '/api/:path*',
        destination: `${apiBaseUrl}/api/:path*`,
      },
    ];
  },
};

module.exports = nextConfig;