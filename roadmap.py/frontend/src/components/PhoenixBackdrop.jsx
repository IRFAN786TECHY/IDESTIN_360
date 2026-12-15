import React from 'react';

/**
 * Purely decorative animated inline-SVG Phoenix for the Sign In page only (Option B layered SVG).
 * Front-left rising silhouette with spread wings, left-facing crested head,
 * flowing cascading tail, faint lower reflection, and bottom-right sparkle star.
 */
export default function PhoenixBackdrop() {
  return (
    <div className="auth-phoenix-layer" aria-hidden="true">
      {/* Animated Flying Phoenix Bird on the right side, behind the Sign In card */}
      <div className="auth-phoenix-bird-wrap">
        <svg
          className="auth-phoenix-svg"
          viewBox="0 0 560 640"
          fill="none"
          xmlns="http://www.w3.org/2000/svg"
        >
          <defs>
            {/* Smooth flat-style white to silver-blue gradients (no outlines) */}
            <linearGradient id="phxBodyGrad" x1="25%" y1="5%" x2="80%" y2="95%">
              <stop offset="0%" stopColor="#FFFFFF" stopOpacity="0.98" />
              <stop offset="52%" stopColor="#F1F6FF" stopOpacity="0.92" />
              <stop offset="100%" stopColor="#B8CEE8" stopOpacity="0.72" />
            </linearGradient>

            <linearGradient id="phxWingLeftTop" x1="85%" y1="90%" x2="8%" y2="8%">
              <stop offset="0%" stopColor="#FFFFFF" stopOpacity="0.96" />
              <stop offset="48%" stopColor="#E6EFFB" stopOpacity="0.86" />
              <stop offset="82%" stopColor="#B4CCE8" stopOpacity="0.6" />
              <stop offset="100%" stopColor="#89AEDB" stopOpacity="0.22" />
            </linearGradient>

            <linearGradient id="phxWingLeftDeep" x1="90%" y1="75%" x2="5%" y2="25%">
              <stop offset="0%" stopColor="#DCE8F8" stopOpacity="0.88" />
              <stop offset="60%" stopColor="#A9C4E4" stopOpacity="0.54" />
              <stop offset="100%" stopColor="#6D97CE" stopOpacity="0.14" />
            </linearGradient>

            <linearGradient id="phxWingRightTop" x1="10%" y1="92%" x2="92%" y2="8%">
              <stop offset="0%" stopColor="#FFFFFF" stopOpacity="0.98" />
              <stop offset="45%" stopColor="#EAF2FD" stopOpacity="0.88" />
              <stop offset="78%" stopColor="#B8D0EC" stopOpacity="0.62" />
              <stop offset="100%" stopColor="#8FB3DE" stopOpacity="0.24" />
            </linearGradient>

            <linearGradient id="phxWingRightDeep" x1="12%" y1="85%" x2="92%" y2="18%">
              <stop offset="0%" stopColor="#E0ECFA" stopOpacity="0.9" />
              <stop offset="58%" stopColor="#AEC8E6" stopOpacity="0.56" />
              <stop offset="100%" stopColor="#729BD1" stopOpacity="0.16" />
            </linearGradient>

            <linearGradient id="phxTailCascade" x1="25%" y1="0%" x2="72%" y2="100%">
              <stop offset="0%" stopColor="#FFFFFF" stopOpacity="0.92" />
              <stop offset="32%" stopColor="#E2EEFC" stopOpacity="0.68" />
              <stop offset="68%" stopColor="#9EC0E6" stopOpacity="0.28" />
              <stop offset="100%" stopColor="#6090CA" stopOpacity="0" />
            </linearGradient>

            <linearGradient id="phxReflectionGrad" x1="50%" y1="0%" x2="50%" y2="100%">
              <stop offset="0%" stopColor="#DCEAFE" stopOpacity="0.24" />
              <stop offset="55%" stopColor="#93C5FD" stopOpacity="0.09" />
              <stop offset="100%" stopColor="#2F6FD0" stopOpacity="0" />
            </linearGradient>

            <radialGradient id="phxAura" cx="50%" cy="38%" r="48%">
              <stop offset="0%" stopColor="#F4F8FF" stopOpacity="0.32" />
              <stop offset="48%" stopColor="#93C5FD" stopOpacity="0.14" />
              <stop offset="82%" stopColor="#2F6FD0" stopOpacity="0.04" />
              <stop offset="100%" stopColor="#0A1F52" stopOpacity="0" />
            </radialGradient>
          </defs>

          {/* Soft blue aura behind the rising phoenix */}
          <circle cx="282" cy="238" r="218" fill="url(#phxAura)" className="auth-phoenix-glow" />

          {/* Faint semi-transparent mirrored reflection below the bird */}
          <g className="auth-phoenix-reflection" transform="translate(0, 650) scale(1, -0.34)" opacity="0.22">
            {/* Mirrored wing tips silhouette */}
            <path
              d="M262 246 C 210 198, 128 138, 46 96 C 98 152, 162 206, 246 254 Z"
              fill="url(#phxReflectionGrad)"
            />
            <path
              d="M294 238 C 362 172, 444 96, 534 46 C 482 124, 412 190, 314 252 Z"
              fill="url(#phxReflectionGrad)"
            />
            {/* Mirrored tail shimmer */}
            <path
              d="M276 300 C 310 385, 345 455, 395 520 C 350 475, 305 405, 266 312 Z"
              fill="url(#phxReflectionGrad)"
            />
          </g>

          {/* Long cascading curved tail feathers sweeping down and slightly right */}
          <g className="auth-phoenix-tail">
            {/* Inner sweeping white cascade plume */}
            <path
              d="M276 296 C 272 372, 294 452, 344 532 C 366 566, 390 594, 412 618 C 378 594, 346 558, 316 510 C 278 446, 258 374, 264 300 Z"
              fill="url(#phxTailCascade)"
            />
            {/* Main primary S-curve tail ribbon */}
            <path
              d="M286 292 C 296 368, 330 448, 384 522 C 412 560, 440 590, 466 614 C 428 592, 394 558, 358 510 C 312 444, 282 372, 274 298 Z"
              fill="url(#phxTailCascade)"
            />
            {/* Secondary trailing plume */}
            <path
              d="M294 288 C 318 358, 362 430, 422 496 C 452 530, 478 558, 498 580 C 460 554, 422 520, 384 472 C 336 410, 302 350, 286 294 Z"
              fill="url(#phxTailCascade)"
            />
            {/* Soft lower left wispy tail curve */}
            <path
              d="M270 302 C 254 374, 262 456, 296 536 C 314 574, 336 604, 354 624 C 322 598, 292 558, 268 498 C 244 434, 244 366, 260 302 Z"
              fill="url(#phxTailCascade)"
              opacity="0.82"
            />
            {/* Delicate outermost tail accent */}
            <path
              d="M298 282 C 336 336, 392 394, 456 446 C 482 468, 504 486, 520 502 C 482 478, 442 446, 396 402 C 348 354, 310 314, 292 288 Z"
              fill="url(#phxTailCascade)"
              opacity="0.72"
            />
          </g>

          {/* Left Wing: pointed, layered feathers fanning out to the upper left */}
          <g className="auth-phoenix-wing-left">
            {/* Primary uppermost pointed feather */}
            <path
              d="M266 232 C 206 168, 128 106, 44 68 C 94 114, 158 164, 248 238 Z"
              fill="url(#phxWingLeftTop)"
            />
            {/* Second long pointed feather */}
            <path
              d="M262 240 C 194 188, 114 142, 34 116 C 92 152, 162 192, 246 248 Z"
              fill="url(#phxWingLeftTop)"
            />
            {/* Third layered feather */}
            <path
              d="M260 250 C 188 212, 116 184, 48 172 C 106 196, 174 222, 246 258 Z"
              fill="url(#phxWingLeftDeep)"
            />
            {/* Fourth mid feather */}
            <path
              d="M260 260 C 196 236, 134 224, 78 226 C 132 238, 190 250, 248 268 Z"
              fill="url(#phxWingLeftDeep)"
            />
            {/* Fifth inner lower feather */}
            <path
              d="M262 268 C 208 260, 158 264, 116 280 C 166 276, 212 276, 252 278 Z"
              fill="url(#phxWingLeftTop)"
              opacity="0.78"
            />
          </g>

          {/* Right Wing: larger, sweeping up high to the upper right with long tapered tips */}
          <g className="auth-phoenix-wing-right">
            {/* Towering uppermost sweeping primary feather */}
            <path
              d="M288 224 C 344 134, 424 58, 522 18 C 464 82, 392 148, 304 228 Z"
              fill="url(#phxWingRightTop)"
            />
            {/* Second sweeping upper-right feather */}
            <path
              d="M292 232 C 362 156, 444 96, 540 72 C 476 124, 398 176, 308 238 Z"
              fill="url(#phxWingRightTop)"
            />
            {/* Third long tapered feather */}
            <path
              d="M296 240 C 374 182, 456 138, 544 128 C 476 164, 396 202, 312 248 Z"
              fill="url(#phxWingRightDeep)"
            />
            {/* Fourth fanned mid-upper feather */}
            <path
              d="M298 250 C 378 208, 456 182, 530 184 C 462 206, 388 230, 312 258 Z"
              fill="url(#phxWingRightDeep)"
            />
            {/* Fifth lower sweeping feather */}
            <path
              d="M298 260 C 372 234, 440 224, 500 234 C 436 244, 374 254, 310 268 Z"
              fill="url(#phxWingRightTop)"
              opacity="0.82"
            />
            {/* Sixth inner wing covert feather */}
            <path
              d="M296 270 C 354 256, 408 258, 454 274 C 400 272, 352 272, 306 280 Z"
              fill="url(#phxWingRightDeep)"
              opacity="0.72"
            />
          </g>

          {/* Smooth white-to-silver-blue chest, body, neck & small left-facing crested head */}
          <g className="auth-phoenix-glow">
            {/* Crest: 4 thin elegant swept-back head feathers */}
            <path
              d="M262 162 C 276 140, 298 124, 326 116 C 304 130, 284 146, 268 166 Z"
              fill="url(#phxBodyGrad)"
            />
            <path
              d="M265 166 C 284 148, 308 138, 336 136 C 310 146, 288 156, 270 171 Z"
              fill="url(#phxWingRightDeep)"
            />
            <path
              d="M268 171 C 288 158, 312 152, 338 156 C 314 160, 292 166, 272 176 Z"
              fill="url(#phxBodyGrad)"
              opacity="0.86"
            />
            <path
              d="M259 160 C 270 138, 288 118, 312 104 C 292 122, 276 142, 264 162 Z"
              fill="url(#phxWingLeftTop)"
              opacity="0.9"
            />

            {/* Small elegant head facing left with pointed beak */}
            <path
              d="M230 176 L 249 169 C 254 161, 264 159, 271 165 C 276 171, 275 181, 272 192 C 268 206, 278 220, 290 234 C 304 252, 304 282, 286 302 C 276 312, 264 304, 258 286 C 250 264, 254 234, 258 208 C 260 192, 254 182, 246 180 L 230 176 Z"
              fill="url(#phxBodyGrad)"
            />
          </g>

          {/* Subtle floating sparkles */}
          <circle cx="175" cy="148" r="2.2" fill="#FFFFFF" className="auth-sparkle-dot auth-sparkle-1" />
          <circle cx="445" cy="112" r="2.4" fill="#DBEAFE" className="auth-sparkle-dot auth-sparkle-2" />
          <circle cx="408" cy="365" r="2" fill="#FFFFFF" className="auth-sparkle-dot auth-sparkle-3" />
          <circle cx="215" cy="440" r="1.8" fill="#BFDBFE" className="auth-sparkle-dot auth-sparkle-4" />
          <circle cx="332" cy="336" r="1.8" fill="#F4F8FF" className="auth-sparkle-dot auth-sparkle-5" />
          <circle cx="262" cy="402" r="2" fill="#E0F2FE" className="auth-sparkle-dot auth-sparkle-6" />
        </svg>
      </div>

      {/* Small four-point sparkle star at bottom right */}
      <svg
        className="auth-phoenix-star"
        viewBox="0 0 64 64"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
      >
        <path
          d="M32 4 L36.8 27.2 L60 32 L36.8 36.8 L32 60 L27.2 36.8 L4 32 L27.2 27.2 Z"
          fill="#F4F8FF"
          fillOpacity="0.88"
        />
      </svg>
    </div>
  );
}
