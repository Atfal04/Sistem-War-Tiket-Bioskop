import "./globals.css";
import Shell from "../components/Shell";
export const metadata = { title: "Sistem War Ticket Bioskop" };
export default function Layout({ children }) {
  return (<html lang="id"><head>
    <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@400;700;800&display=swap" />
  </head><body><Shell>{children}</Shell></body></html>);
}
