import "./globals.css";
import Header from "../components/Header.jsx";
import Footer from "../components/Footer.jsx";
import { ApiKeyProvider } from "../context/ApiKeyContext.jsx";

export const metadata = {
  title: "Retell Exporter",
  description: "Export + Transcribe Retell calls (Next.js frontend)"
};

export default function RootLayout({ children }) {
  return (
    <html lang="en" className="dark">
      <body className="bg-bg text-text min-h-screen flex flex-col">
        <ApiKeyProvider>
          <Header />
          <main className="flex-grow">{children}</main>
          <Footer />
        </ApiKeyProvider>
      </body>
    </html>
  );
}
