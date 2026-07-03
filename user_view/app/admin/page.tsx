"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { getApiUrl } from "@/lib/api";

export default function LoginPage() {
  const router = useRouter();

  const [user, setUser] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const API_URL = process.env.NEXT_PUBLIC_API_URL;

  const handleLogin = async () => {
    try {
      const API_URL = await getApiUrl();
      const res = await fetch(`${API_URL}/login`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          user,
          password,
        }),
      });
      console.log("API_URL:", API_URL);
      if (!res.ok) {
        throw new Error("Login failed");
      }

      const data = await res.json();
      console.log(data);

      router.push("/");

    } catch (err) {
      console.error("Login failed", err);
    }
  };

  return (
    <main className="min-h-screen flex items-center justify-center bg-gray-100 p-6">

      <div className="w-full max-w-md">

        {/* Caption */}
        <div className="text-center mb-4">
          <p className="text-sm font-semibold text-gray-700">
            Sign in to access your account
          </p>
        </div>

        {/* Card */}
        <div className="
          bg-gray-50/70
          backdrop-blur-xl
          border border-gray-200
          rounded-3xl
          p-8
          shadow-xl
        ">

          <form className="space-y-5">

            {/* USER */}
            <div>
              <label className="text-sm text-gray-700">User</label>

              <input
                type="text"
                value={user}
                onChange={(e) => setUser(e.target.value)}
                placeholder="Enter your user"
                className="
                  mt-2 w-full rounded-xl
                  bg-white/60
                  border border-gray-300
                  px-4 py-3
                  text-gray-900
                  placeholder:text-gray-400
                  outline-none
                  focus:ring-2 focus:ring-gray-300
                "
              />
            </div>

            {/* PASSWORD */}
            <div>
              <label className="text-sm text-gray-700">Password</label>

              <div className="relative">
                <input
                  type={showPassword ? "text" : "password"}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="••••••••"
                  className="
                    mt-2 w-full rounded-xl
                    bg-white/60
                    border border-gray-300
                    px-4 py-3
                    text-gray-900
                    placeholder:text-gray-400
                    outline-none
                    focus:ring-2 focus:ring-gray-300
                  "
                />

                <button
                  type="button"
                  onClick={() => setShowPassword(!showPassword)}
                  className="absolute right-3 top-4 text-sm text-gray-500"
                >
                  {showPassword ? "Hide" : "Show"}
                </button>
              </div>
            </div>

            {/* LOGIN BUTTON */}
            <button
              type="button"
              onClick={handleLogin}
              className="
                w-full py-3 rounded-xl
                bg-gray-900
                text-white font-semibold
                hover:bg-gray-800
                transition
                shadow-md
              "
            >
              Sign In
            </button>

          </form>

        </div>

      </div>

    </main>
  );
}