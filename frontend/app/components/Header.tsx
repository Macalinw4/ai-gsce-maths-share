"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

export default function Header() {
    const pathname = usePathname();

    const NavLink = ({ href, label }: { href: string; label: string }) => {
        const active = pathname === href;
        return (
            <Link
                href={href}
                style={{
                    textDecoration: "none",
                    padding: "0.35rem 0.6rem",
                    borderRadius: 8,
                    border: active ? "2px solid #111" : "1px solid #ddd",
                    background: active ? "#111" : "#fff",
                    color: active ? "#fff" : "#111",
                    fontWeight: 600,
                }}
            >
                {label}
            </Link>
        );
    };

    return (
        <div
            style={{
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
                padding: "0.8rem 1rem",
                borderBottom: "1px solid #eee",
                marginBottom: 12,
                background: "#fafafa",
                position: "sticky",
                top: 0,
                zIndex: 10,
            }}
        >
            <Link
                href="/"
                style={{
                    fontWeight: 800,
                    fontSize: 18,
                    textDecoration: "none",
                    color: "#111",
                    letterSpacing: 0.2,
                }}
            >
                AI GCSE Maths
            </Link>

            <nav style={{ display: "flex", gap: 10 }}>
                <NavLink href="/" label="Practice" />
                <NavLink href="/paper" label="Paper" />
                <NavLink href="/progress" label="Progress" />
            </nav>
        </div>
    );
}

