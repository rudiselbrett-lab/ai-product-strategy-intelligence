"""Theme catalog for the mock data generator.

Each ThemeSpec plants a known signal in the dataset: a customer problem (or
praise, or feature ask) with a controlled volume, sentiment, and time trend.
The generator writes the realized counts to data/ground_truth_themes.json so
the Signal Analysis Engine can be evaluated against known truth.

Template slots ({days}, {amount}, ...) are filled randomly per record to keep
text varied while staying on-theme.
"""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class ThemeSpec:
    key: str
    name: str
    product_area: str
    sentiment: str            # dominant sentiment: negative | neutral | positive
    weight: float             # relative share of total volume
    trend: str                # rising | flat | declining
    description: str          # ground-truth customer problem, one sentence
    templates: tuple[str, ...]
    # Optional skews (weights merged over uniform defaults)
    source_weights: dict[str, float] = field(default_factory=dict)
    segment_weights: dict[str, float] = field(default_factory=dict)


THEMES: tuple[ThemeSpec, ...] = (
    # ------------------------------------------------------------------ payments
    ThemeSpec(
        key="payment_transparency",
        name="Payment transparency",
        product_area="payments",
        sentiment="negative",
        weight=8.0,
        trend="flat",
        description="Customers do not know when transfers will complete or where their money is in flight.",
        templates=(
            "I sent a transfer {days} days ago and I still have no idea where the money is. There is no status anywhere in the app.",
            "Why can't I see when my payment will actually arrive? The confirmation just says 'processing' with no date.",
            "Transferred {amount} to my landlord and had no way to tell him when it would land. Embarrassing.",
            "The wire went out {days} days ago and the recipient says nothing has arrived. No tracking, no updates, nothing.",
            "Please add a tracker for payments like every delivery app has. 'Processing' is not a status.",
            "Support couldn't even tell me when my transfer would clear. How does the bank not know where my own money is?",
            "Scheduled a payment for my supplier and it just disappeared into a black hole for {days} days. I need visibility on outgoing payments.",
            "My mortgage payment showed as pending for {days} days with no explanation. I almost got charged a late fee because I couldn't tell if it went through.",
            "There is no estimated arrival time on external transfers. {competitor} shows exactly when funds will land.",
        ),
        source_weights={"support_ticket": 3.0, "customer_feedback": 2.0, "app_review": 1.5},
        segment_weights={"retail": 2.0, "small_business": 1.5},
    ),
    ThemeSpec(
        key="instant_transfer_praise",
        name="Instant transfer praise",
        product_area="payments",
        sentiment="positive",
        weight=3.0,
        trend="flat",
        description="Customers love that transfers between own accounts and to contacts arrive instantly.",
        templates=(
            "Instant transfers between my accounts are fantastic. Money moves before I've closed the app.",
            "Sent money to my daughter and it arrived in seconds. This is how banking should work.",
            "The instant payment feature alone is why I moved my checking account here.",
            "Paid a contractor through the app and he had the money immediately. Really impressive.",
            "Love that internal transfers post instantly, even on weekends.",
        ),
        source_weights={"app_review": 2.5, "survey_response": 2.0},
    ),
    ThemeSpec(
        key="recurring_payment_failures",
        name="Recurring payment failures",
        product_area="payments",
        sentiment="negative",
        weight=2.5,
        trend="flat",
        description="Scheduled and recurring payments fail silently, with no notification to the customer.",
        templates=(
            "My autopay failed this month and I only found out from the late notice. The bank never told me.",
            "Recurring transfer to savings just stopped running in {month_word}. No error, no email, it just stopped.",
            "Second time a scheduled vendor payment failed without any alert. This is costing my business real money.",
            "If a scheduled payment fails you should notify me immediately, not let me discover it {days} days later.",
            "Autopay skipped my card bill and I got hit with interest. Zero notification from your side.",
        ),
        source_weights={"support_ticket": 3.0},
        segment_weights={"small_business": 2.5},
    ),
    ThemeSpec(
        key="multi_currency_request",
        name="Multi-currency accounts request",
        product_area="payments",
        sentiment="neutral",
        weight=2.0,
        trend="flat",
        description="Customers ask for multi-currency balances and cheaper international payments.",
        templates=(
            "Would love to hold EUR and GBP balances in my account. I get paid by clients in Europe every month.",
            "Please add multi-currency support. Converting through you costs me about {amount} per invoice compared to a fintech wallet.",
            "Any plans for international accounts? My business pays suppliers in three currencies.",
            "Feature request: let me see FX rates before I send an international payment, and hold foreign currency balances.",
            "I use {competitor} just for international transfers because your FX fees are too high. Would rather keep it all here.",
        ),
        source_weights={"feature_request": 4.0},
        segment_weights={"small_business": 2.0, "commercial": 2.0},
    ),
    # ------------------------------------------------------- mobile_banking
    ThemeSpec(
        key="biometric_login_failures",
        name="Biometric login failures after app updates",
        product_area="mobile_banking",
        sentiment="negative",
        weight=4.5,
        trend="rising",
        description="Face/fingerprint login breaks after app updates, forcing password resets and lockouts.",
        templates=(
            "Every time the app updates, Face ID stops working and I have to re-enroll. It's happened {times} times now.",
            "Fingerprint login broke again after the latest update on my {phone_os} phone. Locked out for {minutes} minutes before the reset worked.",
            "The app logged me out after the update and rejected my correct password twice. Then it locked my account.",
            "Face ID worked yesterday, updated the app this morning, now it just spins and dumps me to the password screen.",
            "I've had to reset my password {times} times this quarter because biometric login keeps breaking. Unacceptable for a banking app.",
            "After update {version} the app won't accept fingerprint on Android. Support told me to reinstall — that shouldn't be the fix.",
            "Got locked out right when I needed to approve a payment because the update killed biometrics. This keeps getting worse.",
        ),
        source_weights={"app_review": 3.0, "support_ticket": 2.5},
    ),
    ThemeSpec(
        key="app_redesign_praise",
        name="App redesign praise",
        product_area="mobile_banking",
        sentiment="positive",
        weight=2.5,
        trend="flat",
        description="Customers find the redesigned app home screen clean and fast.",
        templates=(
            "The new home screen is so much cleaner. I can see all my balances at a glance now.",
            "Whoever redesigned the app deserves a raise. Fast, clear, and I found everything without hunting.",
            "New app layout is a big improvement — moving money takes half the taps it used to.",
            "Really liking the updated design. Feels like a modern app instead of a bank portal from 2012.",
        ),
        source_weights={"app_review": 3.5},
    ),
    ThemeSpec(
        key="spending_insights_request",
        name="Spending insights & budgeting request",
        product_area="mobile_banking",
        sentiment="neutral",
        weight=2.5,
        trend="flat",
        description="Customers want spending categorization, budgets, and insights inside the app.",
        templates=(
            "Please add spending categories and a monthly budget view. I export to a spreadsheet today and it's painful.",
            "Feature request: show me where my money goes each month. Every fintech app has this.",
            "Would pay for a proper budgeting feature built into the app instead of linking my account to a third party.",
            "Can you add merchant categorization? My statement is just a wall of cryptic merchant strings.",
            "I want alerts when my spending in a category runs ahead of normal. The data is all there.",
        ),
        source_weights={"feature_request": 4.0, "survey_response": 1.5},
    ),
    ThemeSpec(
        key="app_crash_transfers",
        name="App crashes on transfer screen",
        product_area="mobile_banking",
        sentiment="negative",
        weight=1.5,
        trend="declining",
        description="The app crashes on the transfer confirmation screen on older devices (declining since a fix shipped).",
        templates=(
            "App crashes every time I hit confirm on a transfer. Happens on my {phone_os} phone, {times} times this week.",
            "Still getting crashes on the transfer screen. Have to use the website to move money, which defeats the point.",
            "Transfer screen froze and crashed, and I couldn't tell if the money actually sent. Terrifying for a banking app.",
            "The confirm-transfer crash seems better after the last update but it still happened once this week.",
        ),
        source_weights={"app_review": 2.5, "support_ticket": 2.0},
    ),
    # ------------------------------------------------------ fraud_detection
    ThemeSpec(
        key="false_positive_declines",
        name="False-positive fraud declines",
        product_area="fraud_detection",
        sentiment="negative",
        weight=4.5,
        trend="rising",
        description="Legitimate transactions are declined as suspected fraud, especially while traveling, with no fast self-serve unblock.",
        templates=(
            "My card was declined at dinner in {city} even though I set a travel notice. Humiliating, and the fraud line had a {minutes}-minute wait.",
            "Third false fraud alert this month for normal purchases. You're protecting me from my own groceries.",
            "Card blocked for 'suspicious activity' that was just me buying a flight. Took {hours} hours to get it unblocked.",
            "Why does a {amount} online purchase trigger a block when I buy from that site every month?",
            "Traveling for work and my card gets frozen every single trip. The app should let me verify and unblock instantly.",
            "Fraud system declined my client dinner payment in front of customers. I called, verified, and it happened again two days later.",
            "Set a travel notice, card still declined abroad. What is the travel notice even for?",
        ),
        source_weights={"support_ticket": 3.0, "customer_feedback": 2.0},
        segment_weights={"retail": 1.5, "wealth_management": 2.0, "small_business": 1.5},
    ),
    ThemeSpec(
        key="fraud_alert_praise",
        name="Fraud alert responsiveness praise",
        product_area="fraud_detection",
        sentiment="positive",
        weight=1.5,
        trend="flat",
        description="Customers appreciate fast, clear fraud alerts that caught genuine fraud.",
        templates=(
            "You caught a fraudulent charge within seconds and texted me before I'd even noticed. Impressive.",
            "The fraud team froze my card after a skimmer incident and had a new card to me in {days} days. Great handling.",
            "Real-time fraud texts with approve/deny buttons are excellent. Caught an actual fraud attempt last week.",
        ),
        source_weights={"survey_response": 2.0, "customer_feedback": 2.0},
    ),
    ThemeSpec(
        key="card_controls_request",
        name="Self-serve card controls request",
        product_area="fraud_detection",
        sentiment="neutral",
        weight=1.5,
        trend="flat",
        description="Customers want granular self-serve card controls: instant lock, merchant/category blocks, geographic rules.",
        templates=(
            "Please add per-merchant card blocking. I want to block one subscription without killing the whole card.",
            "Feature request: let me lock my card by region. I never use it outside the country except when traveling.",
            "I want to freeze online transactions but keep in-store working. Other banks have this.",
            "Give me a switch to disable contactless above {amount}. Would rather control this myself than call support.",
        ),
        source_weights={"feature_request": 4.0},
    ),
    # ------------------------------------------------------ account_opening
    ThemeSpec(
        key="kyc_document_upload",
        name="KYC document upload failures",
        product_area="account_opening",
        sentiment="negative",
        weight=4.0,
        trend="flat",
        description="Identity document uploads fail or sit in review with no status, stalling account opening for days.",
        templates=(
            "Tried to upload my driver's license {times} times and it kept failing with a generic error. Gave up and went to a branch.",
            "My account application has said 'documents under review' for {days} days. No timeline, no way to check status.",
            "The ID photo upload rejected every picture I took, then finally accepted the same photo on the {times}th try.",
            "Started opening a business account online and got stuck at document verification for two weeks. Ended up at {competitor} — they opened it same day.",
            "Uploaded my passport and heard nothing for {days} days. Then an email asked for the exact same document again.",
            "Application status page just says 'in progress'. In progress where? For how long? I need this account for payroll.",
        ),
        source_weights={"support_ticket": 2.5, "customer_feedback": 2.0},
        segment_weights={"small_business": 2.0},
    ),
    ThemeSpec(
        key="joint_account_request",
        name="Online joint account opening request",
        product_area="account_opening",
        sentiment="neutral",
        weight=1.5,
        trend="flat",
        description="Customers want to open joint accounts fully online instead of visiting a branch.",
        templates=(
            "Why can't my partner and I open a joint account in the app? Requiring a branch visit in {year} is absurd.",
            "Feature request: online joint account opening with both parties verifying from their own phones.",
            "Tried to add my spouse to my account online — dead end, 'visit a branch'. Everything else works remotely.",
        ),
        source_weights={"feature_request": 3.5},
    ),
    ThemeSpec(
        key="fast_open_praise",
        name="Fast personal account opening praise",
        product_area="account_opening",
        sentiment="positive",
        weight=1.5,
        trend="flat",
        description="Personal checking accounts open in minutes and customers notice.",
        templates=(
            "Opened my checking account from my couch in about {minutes} minutes. Card arrived in {days} days. Smooth.",
            "Signup was genuinely fast — verified my ID with a selfie and was funded the same afternoon.",
            "Easiest account opening I've done. The whole thing took one coffee.",
        ),
        source_weights={"survey_response": 2.0, "app_review": 2.0},
    ),
    # -------------------------------------------------------------- lending
    ThemeSpec(
        key="loan_status_visibility",
        name="Loan application status invisibility",
        product_area="lending",
        sentiment="negative",
        weight=3.5,
        trend="flat",
        description="Loan applicants cannot see where their application stands or what is blocking it.",
        templates=(
            "Applied for a home equity loan {weeks} weeks ago. The portal still says 'application received'. That's it. Received.",
            "Nobody can tell me the status of my business loan. Every call gets a different answer and another {days}-day estimate.",
            "The mortgage tracker shows three vague stages. I found out we were missing a document only when I called to complain.",
            "Why do I learn about underwriting requests by postal mail a week later instead of an app notification the same day?",
            "My loan officer went quiet for {days} days during closing. A status page with next steps would have saved five phone calls.",
            "Small business loan application feels like a black box. Tell me what stage it's in and what you need from me.",
        ),
        source_weights={"support_ticket": 2.0, "customer_feedback": 2.5},
        segment_weights={"retail": 1.5, "small_business": 2.0},
    ),
    ThemeSpec(
        key="rate_transparency",
        name="Rate and fee transparency in lending",
        product_area="lending",
        sentiment="negative",
        weight=1.5,
        trend="flat",
        description="Advertised rates differ from offered rates with no explanation of the difference.",
        templates=(
            "The advertised rate was {rate}% but my offer came back {rate2}% with no explanation of why.",
            "Show me what drives my rate. My credit score is excellent and the offer was a full point above the advertised range.",
            "Got quoted origination fees at closing that never appeared in the estimate. Felt like a bait and switch.",
        ),
        source_weights={"customer_feedback": 2.0, "survey_response": 1.5},
    ),
    ThemeSpec(
        key="prequal_request",
        name="Soft-pull prequalification request",
        product_area="lending",
        sentiment="neutral",
        weight=1.5,
        trend="flat",
        description="Customers want rate prequalification without a hard credit inquiry.",
        templates=(
            "Please offer prequalification with a soft credit pull. I won't take a hard inquiry just to see a rate.",
            "Feature request: show my personalized loan rate in the app before a full application.",
            "{competitor} shows preapproved offers in-app. I'd start my auto loan here if I could see my rate first.",
        ),
        source_weights={"feature_request": 4.0},
    ),
    # ----------------------------------------------------- customer_service
    ThemeSpec(
        key="bot_escalation_friction",
        name="Chatbot-to-human escalation friction",
        product_area="customer_service",
        sentiment="negative",
        weight=4.0,
        trend="rising",
        description="The support chatbot traps customers in loops and makes reaching a human agent slow or impossible.",
        templates=(
            "Your chatbot sent me in circles for {minutes} minutes before I found the magic words to reach a human.",
            "I typed 'agent' five times and the bot kept suggesting FAQ articles. I just needed a person for a two-minute question.",
            "The chat assistant is fine for balances but useless for anything real, and there's no visible way to escalate.",
            "Spent {minutes} minutes with the bot, got transferred, and the human asked me to repeat everything from scratch.",
            "Ever since the new assistant launched it's gotten harder to reach a real agent. This is going in the wrong direction.",
            "Bot closed my chat as 'resolved' while I was still typing. My issue was not resolved.",
        ),
        source_weights={"customer_feedback": 2.5, "survey_response": 2.0},
    ),
    ThemeSpec(
        key="callback_wait_times",
        name="Phone hold and callback frustration",
        product_area="customer_service",
        sentiment="negative",
        weight=2.0,
        trend="flat",
        description="Long phone holds and callbacks that arrive hours late or not at all.",
        templates=(
            "On hold {minutes} minutes just to unlock my account. Then the call dropped and I started over.",
            "Requested a callback at 10am, got it at {hours}pm while I was in a meeting. Missed it, back of the queue.",
            "The estimated wait said {minutes} minutes and it took three times that. Just be honest about the wait.",
        ),
        source_weights={"survey_response": 2.5, "customer_feedback": 2.0},
    ),
    ThemeSpec(
        key="branch_staff_praise",
        name="Branch and agent service praise",
        product_area="customer_service",
        sentiment="positive",
        weight=2.0,
        trend="flat",
        description="When customers do reach staff, the service quality is praised.",
        templates=(
            "The agent who finally helped me was outstanding — fixed in {minutes} minutes what the app couldn't do in a week.",
            "Branch staff at my local office are wonderful. They sorted out my wire issue on the spot.",
            "Shoutout to the support rep who stayed on past closing to finish my dispute. That's real service.",
        ),
        source_weights={"survey_response": 2.5},
    ),
    # ------------------------------------------------------------- background noise
    ThemeSpec(
        key="noise_misc",
        name="Miscellaneous low-signal feedback",
        product_area="payments",  # overridden per record; see generator
        sentiment="neutral",
        weight=3.0,
        trend="flat",
        description="Background noise: one-off comments that belong to no recurring theme.",
        templates=(
            "The statement PDF layout changed recently. Not better or worse, just different.",
            "Is the routing number the same for wire and ACH? Couldn't find it quickly.",
            "Dark mode in the app would be nice I guess.",
            "My branch changed its Saturday hours. Would be good to see hours in the app.",
            "Received a survey email twice. Minor thing, just letting you know.",
            "The on-hold music is surprisingly good. That's it, that's the feedback.",
            "Can you make the font bigger on the transactions page? Or add a setting for it.",
            "I get too many marketing emails but the product itself is fine.",
            "ATM near my office was out of service twice this month.",
            "Login page remembers my username now, small thing but appreciated.",
        ),
    ),
)
