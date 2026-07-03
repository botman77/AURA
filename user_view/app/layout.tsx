import AdminModal from "@/components/AdminModal";
import Link from "next/link";
import { ReactNode } from "react";
import "./globals.css";
import { FaUpload, FaThLarge, FaDatabase, FaFileAlt } from "react-icons/fa";

export const metadata = {
  title: "AURA",
  description: "Upload and merge Excel reports",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body className="flex flex-col min-h-screen bg-gray-50 text-gray-800">

        <header className="sticky top-0 z-50 bg-white/80 backdrop-blur-md border-b border-gray-200 px-6 py-3 flex items-center justify-between">

          <div className="flex items-center gap-3">
            <div className="w-9 h-9 bg-sky-600 text-white flex items-center justify-center font-bold rounded-lg shadow-sm">
              A
            </div>

            <div className="leading-tight">
              <h1 className="text-base font-semibold text-gray-800">
                AURA
              </h1>
              <p className="text-xs text-gray-500">
    
              </p>
            </div>
          </div>

          <div className="hidden md:flex flex-1 max-w-xl mx-6">
            <div className="relative w-full">


              <svg
                className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400"
                width="16"
                height="16"
                viewBox="0 0 24 24"
                fill="none"
              >
                <path
                  d="M21 21l-4.35-4.35M10.5 18a7.5 7.5 0 1 1 0-15 7.5 7.5 0 0 1 0 15z"
                  stroke="currentColor"
                  strokeWidth="2"
                  strokeLinecap="round"
                />
              </svg>


              <input
                type="text"
                placeholder="Search reports, files, states..."
                className="w-full pl-10 pr-4 py-2 text-sm rounded-full border border-gray-200
                bg-gray-50 text-gray-700 outline-none
                focus:bg-white focus:border-gray-300 focus:ring-2 focus:ring-gray-100 transition"
              />
            </div>
          </div>


          <div className="flex items-center gap-3 text-sm text-gray-500">
            <span className="hidden sm:block">v1.0.2</span>
          </div>

        </header>


        <div className="flex flex-1">


          <aside className="w-64 bg-gray-50 border-r border-gray-200 p-4">

     
            <div className="text-[13px] text-gray-400 uppercase mb-2 tracking-wider">
              Main
            </div>
            <AdminModal />

            <div className="text-[11px] text-gray-400 uppercase mt-5 mb-2 tracking-wider">
              Data
            </div>

            <a
              href="/upload"
              className="flex items-center gap-3 px-3 py-2 rounded-lg text-[14px] text-gray-700 hover:bg-gray-50 hover:text-gray-900 transition"
            >
              <FaUpload />
              Upload Reports
            </a>

      
          
          </aside>

          {/* CONTENT */}
          <main className="flex-1 p-4 sm:p-6">
            {children}
          </main>

        </div>
      </body>
    </html>
  );
}