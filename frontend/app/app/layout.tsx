import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";

// Müasir və ideal görünüş üçün Inter şriftini yükləyirik
const inter = Inter({ subsets: ["latin"], display: 'swap' });

export const metadata: Metadata = {
  title: "Ağıllı keçid sistemi",
  description: "Biometrik Təhlükəsizlik Sistemi",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="az">
      <body className={`${inter.className} antialiased bg-[#0f172a] text-slate-300`}>
        {children}
      </body>
    </html>
  );
}