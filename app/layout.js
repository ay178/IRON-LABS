import './globals.css';

export const metadata = {
  title: 'Iron Labs Financial Intelligence Agent | Meeting War Room',
  description: 'Multi-agent boardroom for AIOPL Track 1 hackathon - SEC filings Q&A',
};

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body className="antialiased">{children}</body>
    </html>
  );
}
