import type { Metadata } from "next";
import { IBM_Plex_Mono, Inter, Space_Grotesk, Syne } from "next/font/google";
import { MotionConfig } from "framer-motion";
import "./globals.css";
import { AuroraBackground } from "@/components/layout/AuroraBackground";
import { Navbar } from "@/components/layout/Navbar";

const syne = Syne({
  subsets: ["latin"],
  weight: ["800"],
  variable: "--font-hero",
  display: "swap",
});

const spaceGrotesk = Space_Grotesk({
  subsets: ["latin"],
  weight: ["600", "700"],
  variable: "--font-heading",
  display: "swap",
});

const inter = Inter({
  subsets: ["latin"],
  weight: ["400", "500", "600"],
  variable: "--font-body",
  display: "swap",
});

const ibmPlexMono = IBM_Plex_Mono({
  subsets: ["latin"],
  weight: ["500"],
  variable: "--font-mono",
  display: "swap",
});

export const metadata: Metadata = {
  title: "Shiksha AI — Learn by Speaking. Understand by Watching.",
  description:
    "Multilingual voice-first AI learning platform with synchronized animated explanations for Indian students in Classes 6–8.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html
      lang="en"
      className={`${syne.variable} ${spaceGrotesk.variable} ${inter.variable} ${ibmPlexMono.variable}`}
    >
      <body className="min-h-screen bg-[#080B1A] text-white antialiased selection:bg-[#783CEB]/40 selection:text-white">
        <MotionConfig reducedMotion="user">
          <AuroraBackground />
          <Navbar />
          <main className="relative z-10 mx-auto w-full max-w-7xl px-4 pb-14 pt-5 sm:px-6 lg:px-8">
            {children}
          </main>
        </MotionConfig>
      </body>
    </html>
  );
}
