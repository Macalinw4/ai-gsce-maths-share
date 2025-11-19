import "./globals.css";
import Header from "./components/Header";

export const metadata = {
  title: "AI GCSE Maths Tool",
  description: "Smart GCSE Maths revision powered by AI",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body
        style={{
          backgroundColor: "#fafafa",
          fontFamily: "system-ui, sans-serif",
          margin: 0,
          padding: 0,
          color: "#111",
        }}
      >
        <Header />
        <main>{children}</main>
      </body>
    </html>
  );
}


