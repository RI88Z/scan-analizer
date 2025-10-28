import React from "react";

export default function Footer(){
  return (
    <footer className="footer">
      © {new Date().getFullYear()} Scan Analyzer — OCR prototype · Built with ❤️
    </footer>
  );
}
