/* Static content snapshot aligned 1:1 with backend seed data (no invented copy). */
window.CYBERSAFE_DATA = {
  "passPercentage": 70,
  "sampleMessages": [
    {
      "label": "Phishing SMS",
      "channel": "sms",
      "text": "URGENT: Your SBI KYC has expired today! Your account will be blocked within 2 hours. Verify your PAN and OTP immediately at http://sbi-kyc-verify.xyz/update or call 9876543210."
    },
    {
      "label": "Digital Arrest Call",
      "channel": "call",
      "text": "This is Inspector Verma calling from Mumbai Cyber Crime Cell and CBI. An illegal parcel with drugs linked to your Aadhaar was seized by customs. A non-bailable arrest warrant is active. You are under digital arrest. Stay on WhatsApp video call, do not inform family, and transfer Rs. 2,50,000 to the RBI safe verification account immediately."
    },
    {
      "label": "Malicious APK",
      "channel": "sms",
      "text": "Pending traffic fine! Install the attached RTO_Challan_2026.apk to view your receipt. Enable unknown sources, bypass Play Protect warning, and allow SMS and Accessibility permissions."
    }
  ],
  "learningModules": [
    {
      "slug": "phishing-awareness",
      "title": "Phishing Awareness",
      "subtitle": "Identify deceptive emails, SMS alerts, and spoofed websites before clicking.",
      "short_description": "Learn how attackers mimic banks, couriers, and workplaces to steal passwords, OTPs, and payment credentials.",
      "icon_name": "mail-shield",
      "reading_minutes": 4,
      "order": 1,
      "overview": "Phishing is a social-engineering attack where scammers impersonate trusted organizations through emails, SMS messages, WhatsApp chats, or fake login pages. Instead of breaking into your device technically, phishing convinces you to hand over credentials, OTPs, or payment details voluntarily.",
      "key_concepts": [
        {
          "title": "Lookalike Domains",
          "body": "Attackers swap characters or add hyphens (for example, sbi-kyc-update.xyz instead of sbi.co.in) so links appear familiar at a glance."
        },
        {
          "title": "Manufactured Urgency",
          "body": "Phrases like 'account blocked in 2 hours' or 'electricity cut tonight' aim to bypass calm verification."
        },
        {
          "title": "Channel Mismatch",
          "body": "Government agencies and major banks never send official KYC or refund requests from personal Gmail accounts or private mobile numbers."
        }
      ],
      "red_flags": [
        "Shortened links (bit.ly, tinyurl) or raw IP addresses replacing official websites.",
        "Requests for your OTP, UPI PIN, CVV, ATM PIN, or internet banking password.",
        "Unexpected courier fee, lottery prize, tax refund, or instant job task offers.",
        "Sender email domains ending in free providers (@gmail.com) or unusual TLDs (.xyz, .top, .click).",
        "Threats of immediate account suspension, SIM blocking, or utility disconnection."
      ],
      "real_world_example": {
        "label": "Typical SMS Phishing Pattern",
        "message": "Dear Customer, your bank KYC is expired today! Your account will be blocked within 2 hours. Update PAN immediately at http://bank-kyc-verify.xyz/login or call 98XXXXXX12.",
        "annotations": [
          "Creates extreme time pressure ('within 2 hours') to prevent checking.",
          "Uses an unofficial lookalike domain (.xyz) over unencrypted HTTP.",
          "Mixes an automated bank claim with a private mobile callback number."
        ]
      },
      "protective_steps": [
        "Never tap links in unexpected SMS or email alerts — open the official app or type the web address manually.",
        "Inspect the full sender address and exact domain name before entering any credential.",
        "Enable two-factor authentication (2FA) using an authenticator app wherever available.",
        "If you suspect a phishing login occurred, change passwords immediately and alert your bank."
      ],
      "quick_check": {
        "question": "You receive an SMS saying your bank account will freeze tonight unless you verify via a bit.ly link. What should you do?",
        "answer": "Ignore the link, open your bank's official mobile app or website directly, and call the verified number on the back of your card if you want confirmation."
      }
    },
    {
      "slug": "digital-arrest-scams",
      "title": "Digital Arrest Scams",
      "subtitle": "Recognize fake police calls, video-call intimidation, and coercion tactics.",
      "short_description": "Understand why real authorities never arrest citizens over video calls or ask for money to prove innocence.",
      "icon_name": "phone-shield",
      "reading_minutes": 5,
      "order": 2,
      "overview": "In a digital arrest scam, fraudsters impersonate police officers, CBI, ED, NCB, TRAI, or customs officials. They claim your Aadhaar, phone number, or an illegal parcel is tied to money laundering or narcotics, then pressure you onto a continuous video call so you cannot contact family — ultimately demanding transfers to a fake 'verification' or 'safe' account.",
      "key_concepts": [
        {
          "title": "There Is No 'Digital Arrest'",
          "body": "No Indian law enforcement agency, court, or regulator arrests or interrogates citizens via WhatsApp, Skype, or Zoom video calls."
        },
        {
          "title": "Forced Isolation",
          "body": "Scammers demand you keep the camera on, forbid hanging up, and warn you not to tell family or lawyers so nobody can break the illusion."
        },
        {
          "title": "Fake 'Safe Accounts'",
          "body": "They instruct victims to move savings into a 'government verification account' claiming funds will be refunded after clearance. They never are."
        }
      ],
      "red_flags": [
        "Automated call claiming your SIM card or courier parcel is blocked due to illegal activity.",
        "Call transferred to a fake officer wearing a uniform against a staged station backdrop.",
        "PDF 'arrest warrants' or 'court summons' delivered over WhatsApp with spelling mistakes.",
        "Orders to stay on camera continuously or keep the investigation secret from family.",
        "Requests to transfer money as a refundable deposit, bail fee, or RBI verification check."
      ],
      "real_world_example": {
        "label": "Typical Video-Call Coercion Script",
        "message": "This is Inspector Sharma, Cyber Crime Cell. An illegal parcel linked to your Aadhaar was seized by customs. A non-bailable warrant is active. Stay on WhatsApp video call, do not inform family, and transfer Rs. 2,50,000 to the RBI safe verification account.",
        "annotations": [
          "Combines multiple agencies (Cyber Crime, Customs, RBI) to intimidate rapidly.",
          "Forces isolation ('stay on video call, do not inform family').",
          "Requests an irreversible transfer to a fabricated 'safe verification account'."
        ]
      },
      "protective_steps": [
        "Disconnect the call immediately — hanging up on a scam call carries zero legal consequence.",
        "Speak right away with a trusted family member, friend, or local police station to verify.",
        "Never share Aadhaar, bank statements, or transfer funds during an unsolicited call.",
        "Report suspected digital arrest numbers and any financial loss immediately via 1930 or cybercrime.gov.in."
      ],
      "quick_check": {
        "question": "A caller wearing a police uniform on WhatsApp video sends a warrant PDF and warns you not to hang up. What is true?",
        "answer": "It is a scam. Legitimate law enforcement never conducts arrests over video call or orders secrecy over WhatsApp. Disconnect and report on 1930."
      }
    },
    {
      "slug": "malicious-applications",
      "title": "Malicious Applications",
      "subtitle": "Spot dangerous app permissions, fake APK installers, and remote-access traps.",
      "short_description": "Learn how rogue APKs and screen-sharing apps hijack OTPs, contacts, and mobile banking sessions.",
      "icon_name": "app-shield",
      "reading_minutes": 4,
      "order": 3,
      "overview": "Malicious applications disguise themselves as everyday files or utilities — such as wedding invitations, traffic e-challan receipts, utility support apps, or cracked premium tools. Once installed outside official app stores, they abuse permissions like SMS reading, Accessibility Services, and screen overlays to steal OTPs and take over banking apps.",
      "key_concepts": [
        {
          "title": "APK Sideloading Risks",
          "body": "Installing .apk files received via WhatsApp, Telegram, or web links skips Play Protect and store security reviews."
        },
        {
          "title": "High-Risk Permissions",
          "body": "Accessibility Services, Read SMS, and Display Over Other Apps allow malware to read one-time passwords and intercept banking taps."
        },
        {
          "title": "Remote-Access Traps",
          "body": "Scammers trick callers into installing legitimate tools like AnyDesk or TeamViewer so they can view and control your phone live."
        }
      ],
      "red_flags": [
        "WhatsApp files disguised as 'Wedding_Invitation.apk', 'RTO_Challan.apk', or 'Bank_Support.apk'.",
        "Prompts to enable 'Install from Unknown Sources' or turn off Google Play Protect.",
        "Simple tools (flashlight, calculator, invitation card) asking for SMS, Contacts, or Accessibility access.",
        "Customer support callers asking you to install AnyDesk, TeamViewer, or QuickSupport.",
        "Sudden battery drain, unexpected pop-ups, overheating, or unknown apps appearing on your home screen."
      ],
      "real_world_example": {
        "label": "Typical APK Trojan Lure",
        "message": "Your vehicle has a pending traffic e-challan of Rs. 1,500. Install the attached RTO_Challan_2026.apk, allow SMS and Accessibility permissions, and bypass Play Protect warning to view your receipt.",
        "annotations": [
          "A legitimate traffic receipt is never distributed as an installable .apk file.",
          "Requests to bypass Play Protect disable built-in malware detection.",
          "SMS and Accessibility access enable silent OTP forwarding and bank takeover."
        ]
      },
      "protective_steps": [
        "Install applications exclusively from official stores (Google Play Store or Apple App Store).",
        "Keep Google Play Protect enabled and review app permissions regularly in Settings.",
        "Never install screen-sharing or remote-access apps at the request of an unknown caller.",
        "If you accidentally installed a suspicious APK, disconnect internet access, uninstall it, revoke permissions, and change passwords from another device."
      ],
      "quick_check": {
        "question": "Why should you never open a file named Wedding_Invite.apk sent on WhatsApp?",
        "answer": "Invitations are images or PDFs, never installable apps (.apk). An APK can silently install spyware or banking trojans designed to read your OTPs."
      }
    }
  ],
  "quizQuestions": [
    {
      "order": 1,
      "module_slug": "phishing-awareness",
      "topic_label": "Phishing Awareness",
      "prompt": "You receive an SMS stating your bank account will be locked in 2 hours unless you update KYC through http://mybank-kyc-alert.xyz. What is the safest action?",
      "options": [
        "Tap the link quickly so your account stays active.",
        "Ignore the link and check directly inside your bank's official app or website.",
        "Reply with your date of birth and OTP to confirm your identity.",
        "Forward the link to friends to see if it opens for them."
      ],
      "correct_index": 1,
      "explanation": "Urgent deadlines paired with lookalike .xyz domains are classic phishing. Always navigate directly through official apps or verified URLs.",
      "id": 1
    },
    {
      "order": 2,
      "module_slug": "phishing-awareness",
      "topic_label": "Phishing Awareness",
      "prompt": "Which of the following is the clearest indicator that an email claiming to be from a government tax agency is a phishing attempt?",
      "options": [
        "It addresses you by your email username and avoids asking for money.",
        "It arrives on a weekday morning.",
        "It is sent from incometax.refund.desk@gmail.com and asks you to sign in via an external link.",
        "It includes a plain-text reminder to keep your tax filing records safe."
      ],
      "correct_index": 2,
      "explanation": "Official government and banking notices do not come from free personal email domains like @gmail.com.",
      "id": 2
    },
    {
      "order": 3,
      "module_slug": "phishing-awareness",
      "topic_label": "Phishing Awareness",
      "prompt": "Which piece of information is a legitimate bank representative ALLOWED to ask you to share over SMS or phone?",
      "options": [
        "Your 6-digit login OTP.",
        "Your card's 3-digit CVV code.",
        "Your UPI PIN.",
        "None of the above — legitimate banks never ask for OTPs, CVVs, or PINs."
      ],
      "correct_index": 3,
      "explanation": "Banks and payment apps never ask customers to reveal OTPs, PINs, CVVs, or passwords over calls, SMS, or email.",
      "id": 3
    },
    {
      "order": 4,
      "module_slug": "phishing-awareness",
      "topic_label": "Phishing Awareness",
      "prompt": "A buyer on a classifieds site sends you a QR code and says: 'Scan this and enter your UPI PIN to receive payment.' What is happening?",
      "options": [
        "You will instantly receive the buyer's payment.",
        "Scanning a QR code and entering your UPI PIN will actually debit money from your account.",
        "It only verifies that your bank account is active.",
        "It safely puts the buyer's funds in escrow."
      ],
      "correct_index": 1,
      "explanation": "You never enter your UPI PIN or scan a QR code to receive money. Doing so authorizes an outgoing transfer.",
      "id": 4
    },
    {
      "order": 5,
      "module_slug": "digital-arrest-scams",
      "topic_label": "Digital Arrest Scams",
      "prompt": "A caller claiming to be from Cyber Crime Police says an illegal parcel is linked to your Aadhaar and orders you to stay on a WhatsApp video call for 'digital arrest.' What should you know?",
      "options": [
        "Real police routinely conduct arrests over WhatsApp video calls.",
        "Hanging up automatically adds an extra criminal charge.",
        "There is no legal procedure called 'digital arrest' — it is a scam and you should disconnect immediately.",
        "You must share your bank statement on camera to clear your name."
      ],
      "correct_index": 2,
      "explanation": "Law enforcement agencies never place anyone under 'digital arrest' via phone or video call. Hang up and verify independently.",
      "id": 5
    },
    {
      "order": 6,
      "module_slug": "digital-arrest-scams",
      "topic_label": "Digital Arrest Scams",
      "prompt": "Why do digital arrest scammers insist that you do NOT tell family members, friends, or a lawyer during the call?",
      "options": [
        "Because video calls drop if another phone rings nearby.",
        "To isolate you emotionally so nobody can spot the scam and stop you from transferring money.",
        "Because courts strictly ban talking to a lawyer during an investigation.",
        "To speed up courier delivery clearance."
      ],
      "correct_index": 1,
      "explanation": "Scammers rely on panic and isolation. Involving a trusted family member breaks the urgency trap immediately.",
      "id": 6
    },
    {
      "order": 7,
      "module_slug": "digital-arrest-scams",
      "topic_label": "Digital Arrest Scams",
      "prompt": "A fake 'CBI officer' instructs you to transfer savings into an 'RBI safe verification account' and promises it will be refunded after inspection. What is the truth?",
      "options": [
        "Funds transferred to safe accounts are always refunded within 48 hours.",
        "RBI operates personal verification accounts for citizens under investigation.",
        "Neither the RBI nor police ever ask citizens to transfer money for verification — it is fraud.",
        "Transferring a smaller test amount is legally safe."
      ],
      "correct_index": 2,
      "explanation": "No government body or bank asks you to wire money into a 'safe' or 'verification' account to prove innocence.",
      "id": 7
    },
    {
      "order": 8,
      "module_slug": "digital-arrest-scams",
      "topic_label": "Digital Arrest Scams",
      "prompt": "Where should you promptly report a suspected digital arrest scam or financial cyber fraud in India?",
      "options": [
        "Send your Aadhaar card to the caller's WhatsApp to open a ticket.",
        "Call the National Cyber Crime Helpline 1930 or report at cybercrime.gov.in.",
        "Install the caller's 'verification' mobile app.",
        "Wait 30 days before informing anyone."
      ],
      "correct_index": 1,
      "explanation": "Fast reporting to 1930 and cybercrime.gov.in gives authorities the best chance to freeze fraudulent accounts.",
      "id": 8
    },
    {
      "order": 9,
      "module_slug": "malicious-applications",
      "topic_label": "Malicious Applications",
      "prompt": "An unknown number sends you a WhatsApp file named 'RTO_Challan_Notice.apk'. What is the safest response?",
      "options": [
        "Install it temporarily just to read the fine amount.",
        "Allow 'Install from Unknown Sources' and inspect it offline.",
        "Do not install it — official traffic notices are never shared as .apk app files.",
        "Forward it to your family group to warn them by having them open it."
      ],
      "correct_index": 2,
      "explanation": "Files ending in .apk are Android application installers, commonly abused to distribute banking trojans and OTP-stealing spyware.",
      "id": 9
    },
    {
      "order": 10,
      "module_slug": "malicious-applications",
      "topic_label": "Malicious Applications",
      "prompt": "Why are Accessibility and Read SMS permissions especially dangerous when requested by an unverified app?",
      "options": [
        "They only change your phone wallpaper automatically.",
        "They allow malware to read incoming OTPs, observe screen content, and interact with banking apps.",
        "They prevent your camera lens from focusing.",
        "They automatically update your official operating system."
      ],
      "correct_index": 1,
      "explanation": "Combining SMS reading and Accessibility access lets malicious apps steal OTPs and perform unauthorized actions on your screen.",
      "id": 10
    },
    {
      "order": 11,
      "module_slug": "malicious-applications",
      "topic_label": "Malicious Applications",
      "prompt": "Someone claiming to be 'customer care' asks you to install AnyDesk or TeamViewer to fix a failed refund. What should you do?",
      "options": [
        "Install it and share the 9-digit access code immediately.",
        "Refuse and disconnect — unknown callers must never be given remote access to your device.",
        "Keep your banking app open while they troubleshoot.",
        "Disable Google Play Protect before granting access."
      ],
      "correct_index": 1,
      "explanation": "Remote-access apps grant full visibility and control over your device, exposing OTPs, banking apps, and private files.",
      "id": 11
    },
    {
      "order": 12,
      "module_slug": "malicious-applications",
      "topic_label": "Malicious Applications",
      "prompt": "You accidentally installed an unknown APK from a message link. What should you do FIRST?",
      "options": [
        "Open your banking app to check if money is still there while online.",
        "Disconnect internet (Wi-Fi/mobile data), uninstall the suspicious app, revoke permissions, and change passwords from another clean device.",
        "Restart the phone once and ignore the app.",
        "Share your OTP with the app to complete uninstallation."
      ],
      "correct_index": 1,
      "explanation": "Cutting internet access immediately stops data exfiltration and remote control while you remove the malicious app and secure accounts.",
      "id": 12
    }
  ]
};
