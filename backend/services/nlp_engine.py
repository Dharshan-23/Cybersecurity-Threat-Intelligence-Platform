from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any


BASE_DIR = Path(__file__).resolve().parents[2]
MODELS_PATH = BASE_DIR / "models" / "threat_taxonomy.json"
STOPWORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "by",
    "for",
    "from",
    "has",
    "in",
    "into",
    "is",
    "it",
    "of",
    "on",
    "or",
    "that",
    "the",
    "to",
    "was",
    "were",
    "will",
    "with",
    "user",
    "users",
    "via",
    "after",
    "during",
    "this",
    "their",
}

SEVERITY_ORDER = ["Low", "Medium", "High", "Critical"]


@dataclass
class ThreatSignal:
    category: str
    keyword: str
    weight: int
    rationale: str


class ThreatIntelEngine:
    def __init__(self) -> None:
        with MODELS_PATH.open("r", encoding="utf-8") as handle:
            taxonomy = json.load(handle)
        self.threat_rules = taxonomy["threat_rules"]
        self.severity_terms = taxonomy["severity_terms"]
        self.log_patterns = taxonomy["log_patterns"]
        self.chat_knowledge = taxonomy["chat_knowledge"]

    def preprocess(self, text: str) -> dict[str, Any]:
        lowered = text.lower()
        tokens = re.findall(r"[a-z0-9\-.]+", lowered)
        filtered = [token for token in tokens if token not in STOPWORDS and len(token) > 2]
        return {"clean_text": lowered, "tokens": filtered}

    def classify_threat(self, text: str) -> tuple[str, list[ThreatSignal], int]:
        prepared = self.preprocess(text)
        signals: list[ThreatSignal] = []
        scores: dict[str, int] = {name: 0 for name in self.threat_rules.keys()}

        for category, meta in self.threat_rules.items():
            for keyword, details in meta["keywords"].items():
                if keyword in prepared["clean_text"]:
                    scores[category] += details["weight"]
                    signals.append(
                        ThreatSignal(
                            category=category,
                            keyword=keyword,
                            weight=details["weight"],
                            rationale=details["reason"],
                        )
                    )

        best_category = max(scores, key=scores.get)
        best_score = scores[best_category]
        if best_score == 0:
            return "Suspicious Activity", [], 10
        return best_category, signals, best_score

    def detect_severity(self, text: str, category: str, base_score: int) -> tuple[str, int]:
        lowered = text.lower()
        risk_score = min(100, base_score * 8)
        severity_index = 0

        for level, keywords in self.severity_terms.items():
            if any(keyword in lowered for keyword in keywords):
                severity_index = max(severity_index, SEVERITY_ORDER.index(level))
                risk_score += 8 + (SEVERITY_ORDER.index(level) * 6)

        if category in {"Ransomware", "Data Breach"}:
            risk_score += 10
            severity_index = max(severity_index, 2)
        if "critical infrastructure" in lowered or "domain admin" in lowered:
            risk_score += 12
            severity_index = max(severity_index, 3)

        risk_score = max(8, min(100, risk_score))
        if risk_score >= 85:
            severity = "Critical"
        elif risk_score >= 65:
            severity = "High"
        elif risk_score >= 40:
            severity = "Medium"
        else:
            severity = SEVERITY_ORDER[severity_index]
        return severity, risk_score

    def summarize(self, text: str, signals: list[ThreatSignal]) -> str:
        sentences = [item.strip() for item in re.split(r"(?<=[.!?])\s+", text.strip()) if item.strip()]
        if not sentences:
            return "No summary available."
        if len(sentences) <= 2:
            return " ".join(sentences[:2])

        keywords = {signal.keyword for signal in signals}
        scored: list[tuple[float, str]] = []
        for sentence in sentences:
            lowered = sentence.lower()
            score = 0.0
            for keyword in keywords:
                if keyword in lowered:
                    score += 3.0
            score += len(re.findall(r"[A-Za-z0-9_-]+", sentence)) / 18.0
            scored.append((score, sentence))

        top_sentences = [sentence for _, sentence in sorted(scored, reverse=True)[:3]]
        ordered = [sentence for sentence in sentences if sentence in top_sentences]
        return " ".join(ordered[:3])

    def extract_keywords(self, signals: list[ThreatSignal], text: str) -> list[str]:
        explicit = list(dict.fromkeys(signal.keyword for signal in sorted(signals, key=lambda item: item.weight, reverse=True)))
        if len(explicit) >= 6:
            return explicit[:6]
        prepared = self.preprocess(text)
        dynamic = []
        for token in prepared["tokens"]:
            if token not in dynamic and len(token) > 4:
                dynamic.append(token)
            if len(explicit) + len(dynamic) >= 6:
                break
        return (explicit + dynamic)[:6]

    def build_highlights(self, text: str, keywords: list[str]) -> list[dict[str, Any]]:
        if not keywords:
            return [{"text": text, "highlight": False}]
        pattern = re.compile("(" + "|".join(re.escape(keyword) for keyword in sorted(keywords, key=len, reverse=True)) + ")", re.IGNORECASE)
        parts = []
        cursor = 0
        for match in pattern.finditer(text):
            start, end = match.span()
            if start > cursor:
                parts.append({"text": text[cursor:start], "highlight": False})
            parts.append({"text": text[start:end], "highlight": True})
            cursor = end
        if cursor < len(text):
            parts.append({"text": text[cursor:], "highlight": False})
        return parts

    def confidence(self, score: int, signal_count: int) -> float:
        raw = 0.35 + min(0.6, (score / 50.0) + (signal_count * 0.04))
        return round(min(0.99, raw), 2)

    def recommendations(self, category: str, severity: str) -> list[str]:
        common = [
            "Validate affected hosts and isolate compromised endpoints if needed.",
            "Preserve telemetry, logs, and indicators for investigation.",
            "Notify the SOC or incident response lead if the activity spreads.",
        ]
        category_actions = {
            "Phishing": ["Enable MFA for impacted accounts.", "Reset potentially exposed passwords.", "Block malicious sender domains and URLs."],
            "Malware": ["Run endpoint scans and quarantine infected binaries.", "Patch vulnerable software used in the infection chain."],
            "Ransomware": ["Disconnect affected systems from the network.", "Verify offline backups before recovery.", "Disable lateral movement pathways and privileged sessions."],
            "Data Breach": ["Rotate exposed credentials and API keys.", "Review outbound transfers and unusual data access.", "Trigger containment and regulatory review workflows."],
            "DDoS": ["Apply rate limiting and upstream scrubbing controls.", "Scale edge protections and review WAF rules."],
            "Insider Threat": ["Audit privilege usage and unusual access patterns.", "Review sensitive file access and anomalous exports."],
            "Vulnerability Exploit": ["Patch exploited services immediately.", "Add compensating controls and network segmentation."],
            "Credential Attack": ["Lock high-risk accounts and enforce MFA.", "Check for password spraying or brute-force activity."],
            "Suspicious Activity": ["Review context manually and enrich with more telemetry."],
        }
        response = category_actions.get(category, []) + common
        if severity in {"High", "Critical"}:
            response.insert(0, "Escalate this incident for immediate triage.")
        return response[:5]

    def analyze(self, text: str) -> dict[str, Any]:
        category, signals, base_score = self.classify_threat(text)
        severity, risk_score = self.detect_severity(text, category, base_score)
        summary = self.summarize(text, signals)
        keywords = self.extract_keywords(signals, text)
        confidence = self.confidence(base_score, len(signals))
        explainability = [
            {
                "keyword": signal.keyword,
                "category": signal.category,
                "weight": signal.weight,
                "rationale": signal.rationale,
            }
            for signal in sorted(signals, key=lambda item: item.weight, reverse=True)[:6]
        ]
        if not explainability:
            explainability = [
                {
                    "keyword": "behavioral anomaly",
                    "category": category,
                    "weight": 1,
                    "rationale": "The text contains suspicious cybersecurity language but no strong exact keyword match.",
                }
            ]

        return {
            "threat_type": category,
            "severity": severity,
            "summary": summary,
            "keywords": keywords,
            "confidence": confidence,
            "risk_score": risk_score,
            "highlights": self.build_highlights(text, keywords),
            "explainability": explainability,
            "recommendations": self.recommendations(category, severity),
        }

    def analyze_logs(self, content: str) -> dict[str, Any]:
        lines = [line for line in content.splitlines() if line.strip()]
        suspicious = []
        category_hits: dict[str, int] = {}
        for index, line in enumerate(lines, start=1):
            lowered = line.lower()
            reasons = []
            detected_category = "Suspicious Activity"
            score = 0
            for pattern in self.log_patterns:
                if re.search(pattern["regex"], lowered):
                    reasons.append(pattern["reason"])
                    detected_category = pattern["category"]
                    score += pattern["weight"]
                    category_hits[detected_category] = category_hits.get(detected_category, 0) + pattern["weight"]
            if reasons:
                suspicious.append(
                    {
                        "line_number": index,
                        "content": line,
                        "threat_type": detected_category,
                        "reasons": reasons,
                        "score": score,
                    }
                )

        if suspicious:
            category = max(category_hits, key=category_hits.get)
            base_score = category_hits[category]
        else:
            category = "Suspicious Activity"
            base_score = 8

        severity, risk_score = self.detect_severity(content, category, base_score)
        explanation = (
            "The engine flagged lines with repeated authentication failures, encoded execution, suspicious network destinations, "
            "or privilege escalation indicators commonly seen during active intrusions."
            if suspicious
            else "No strongly suspicious log patterns were detected in the submitted sample."
        )
        return {
            "threat_type": category,
            "severity": severity,
            "risk_score": risk_score,
            "suspicious_lines": suspicious[:12],
            "explanation": explanation,
            "recommendations": self.recommendations(category, severity),
        }

    def chat(self, message: str) -> dict[str, Any]:
        lowered = message.lower()
        for key, value in self.chat_knowledge.items():
            if key in lowered:
                return {"answer": value}
        if "is this phishing" in lowered or "analyze" in lowered:
            analysis = self.analyze(message)
            answer = (
                f"This looks closest to {analysis['threat_type']} with {analysis['severity']} severity "
                f"and a risk score of {analysis['risk_score']}. Key signals: {', '.join(analysis['keywords'][:4])}."
            )
            return {"answer": answer}
        return {
            "answer": "I can help explain phishing, malware, ransomware, suspicious logs, or quickly assess a threat description you paste here."
        }


engine = ThreatIntelEngine()
