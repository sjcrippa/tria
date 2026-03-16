import type { Metadata } from "next";
import { DM_Sans, JetBrains_Mono } from "next/font/google";
import { Sidebar } from "@/components/dashboard/Sidebar";
import "./globals.css";

const dmSans = DM_Sans({
  variable: "--font-sans",
  subsets: ["latin"],
  weight: ["300", "400", "500", "600", "700"],
});

const jetBrainsMono = JetBrains_Mono({
  variable: "--font-mono",
  subsets: ["latin"],
  weight: ["300", "400", "500", "600", "700"],
});

export const metadata: Metadata = {
  title: "TRIA — Trading Research & Intelligence Agent",
  description: "AI-powered trading analysis dashboard",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="dark">
      <body className={`${dmSans.variable} ${jetBrainsMono.variable} antialiased`}>
        <div className="flex min-h-screen">
          <Sidebar />
          <main className="ml-16 flex-1 lg:ml-56">
            {children}
          </main>
        </div>
      </body>
    </html>
  );
}
