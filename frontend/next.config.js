const withMDX = require('@next/mdx')({ extension: /\.mdx?$/ });
/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  poweredByHeader: false,
  output: 'standalone',
  pageExtensions: ['ts', 'tsx', 'js', 'jsx', 'md', 'mdx'],
  experimental: { optimizePackageImports: ['clsx', 'tailwind-merge', 'recharts'] },
};
module.exports = withMDX(nextConfig);
