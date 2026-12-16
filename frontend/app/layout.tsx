import "./globals.css";
import { Providers } from "./providers";

export const metadata = {
  title: "ИИ-фотобудка",
  description: "Интерактивная фотобудка",
  applicationName: "ИИ-фотобудка",
  manifest: "/manifest.webmanifest",
  appleWebApp: { capable: true, title: "Фотобудка", statusBarStyle: "black-translucent" },
};

export const viewport = { themeColor: "#061558" };

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="ru"><body><Providers>{children}</Providers></body></html>;
}
