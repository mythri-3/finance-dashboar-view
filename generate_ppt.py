"""Generate FinView user-flow PowerPoint presentation."""

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

BASE = Path(__file__).parent
ASSETS = Path(
    r"C:\Users\GUDIBANDA MYTHRI\.cursor\projects\c-Users-GUDIBANDA-MYTHRI-finance-dashboard\assets"
)
OUTPUT = BASE / "FinView-User-Flow-Presentation.pptx"

IMAGES = {
    "dashboard": ASSETS
    / "c__Users_GUDIBANDA_MYTHRI_AppData_Roaming_Cursor_User_workspaceStorage_empty-window_images_image-028e73dd-39d4-4023-9fc1-6cacdffd515a.png",
    "transactions": ASSETS
    / "c__Users_GUDIBANDA_MYTHRI_AppData_Roaming_Cursor_User_workspaceStorage_empty-window_images_image-60a03aaa-c930-4d7c-bd49-0900a39c631a.png",
    "categories": ASSETS
    / "c__Users_GUDIBANDA_MYTHRI_AppData_Roaming_Cursor_User_workspaceStorage_empty-window_images_image-1313897a-9b54-4724-9c73-5c79cef28bc4.png",
    "reports": ASSETS
    / "c__Users_GUDIBANDA_MYTHRI_AppData_Roaming_Cursor_User_workspaceStorage_empty-window_images_image-daf0d6f1-12b8-4903-b2e8-fba242368f09.png",
    "add_transaction": ASSETS
    / "c__Users_GUDIBANDA_MYTHRI_AppData_Roaming_Cursor_User_workspaceStorage_empty-window_images_image-37803d19-7988-43e9-8afb-7949791c2e68.png",
    "settings": ASSETS
    / "c__Users_GUDIBANDA_MYTHRI_AppData_Roaming_Cursor_User_workspaceStorage_empty-window_images_image-f9ac83d4-9c90-4509-9561-042fe6139ed5.png",
}

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)
DARK = RGBColor(15, 23, 42)
ACCENT = RGBColor(99, 102, 241)
MUTED = RGBColor(100, 116, 139)
WHITE = RGBColor(255, 255, 255)


def set_slide_bg(slide, color=DARK):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_textbox(slide, left, top, width, height, text, size=18, bold=False, color=WHITE, align=PP_ALIGN.LEFT):
    box = slide.shapes.add_textbox(left, top, width, height)
    tf = box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(size)
    p.font.bold = bold
    p.font.color.rgb = color
    p.alignment = align
    return box


def add_bullets(slide, left, top, width, height, items, size=16, color=WHITE):
    box = slide.shapes.add_textbox(left, top, width, height)
    tf = box.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = item
        p.level = 0
        p.font.size = Pt(size)
        p.font.color.rgb = color
        p.space_after = Pt(8)
    return box


def add_title_slide(prs, title, subtitle):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide)
    add_textbox(slide, Inches(0.8), Inches(2.2), Inches(11.5), Inches(1.2), title, size=44, bold=True, align=PP_ALIGN.CENTER)
    add_textbox(slide, Inches(1.2), Inches(3.5), Inches(10.8), Inches(1), subtitle, size=20, color=MUTED, align=PP_ALIGN.CENTER)
    add_textbox(slide, Inches(1.2), Inches(5.8), Inches(10.8), Inches(0.5), "FinanceFlow · Personal Finance Dashboard", size=14, color=MUTED, align=PP_ALIGN.CENTER)


def add_section_slide(prs, title, subtitle):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, ACCENT)
    add_textbox(slide, Inches(0.8), Inches(2.8), Inches(11.5), Inches(1), title, size=36, bold=True, align=PP_ALIGN.CENTER)
    add_textbox(slide, Inches(1.2), Inches(4.0), Inches(10.8), Inches(1), subtitle, size=18, color=WHITE, align=PP_ALIGN.CENTER)


def add_content_slide(prs, title, bullets, note=None):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, WHITE)
    add_textbox(slide, Inches(0.6), Inches(0.35), Inches(12), Inches(0.7), title, size=28, bold=True, color=DARK)
    add_bullets(slide, Inches(0.8), Inches(1.2), Inches(11.8), Inches(5.5), bullets, size=17, color=RGBColor(51, 65, 85))
    if note:
        add_textbox(slide, Inches(0.8), Inches(6.5), Inches(11.8), Inches(0.6), note, size=12, color=MUTED)


def add_screenshot_slide(prs, title, image_key, bullets):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, WHITE)
    add_textbox(slide, Inches(0.5), Inches(0.25), Inches(12.3), Inches(0.55), title, size=24, bold=True, color=DARK)

    img_path = IMAGES[image_key]
    slide.shapes.add_picture(str(img_path), Inches(0.4), Inches(0.85), width=Inches(8.2))

    add_bullets(slide, Inches(8.8), Inches(0.9), Inches(4.2), Inches(6.2), bullets, size=13, color=RGBColor(51, 65, 85))


def add_flow_slide(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, WHITE)
    add_textbox(slide, Inches(0.6), Inches(0.35), Inches(12), Inches(0.7), "End-to-End User Flow", size=28, bold=True, color=DARK)

    steps = [
        ("1. Login / Register", "User authenticates with username & password"),
        ("2. Dashboard", "View monthly income, expenses, savings & charts"),
        ("3. Add Transaction", "Record income or expense with category & date"),
        ("4. Transactions", "Browse, filter, edit, or delete entries"),
        ("5. Categories", "Organize spending groups & view totals"),
        ("6. Reports", "Analyze trends over custom date ranges"),
        ("7. Settings", "Update username or change password"),
        ("8. Logout", "End session securely"),
    ]

    y = Inches(1.1)
    for num_title, desc in steps:
        box = slide.shapes.add_shape(1, Inches(0.7), y, Inches(11.8), Inches(0.62))
        box.fill.solid()
        box.fill.fore_color.rgb = RGBColor(241, 245, 249)
        box.line.color.rgb = RGBColor(226, 232, 240)
        tf = box.text_frame
        tf.margin_left = Inches(0.15)
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.text = f"{num_title}  —  {desc}"
        p.font.size = Pt(14)
        p.font.color.rgb = DARK
        y += Inches(0.72)


def add_summary_slide(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide)
    add_textbox(slide, Inches(0.8), Inches(1.5), Inches(11.5), Inches(1), "Summary", size=36, bold=True, align=PP_ALIGN.CENTER)
    bullets = [
        "FinView helps users track, analyse, and decide on personal finances locally.",
        "Dashboard gives instant monthly snapshot with visual charts.",
        "Transactions module is the core data-entry and management hub.",
        "Categories provide structure; Reports reveal long-term patterns.",
        "Settings keeps the account secure and personalized.",
        "Built with Flask, PostgreSQL, Jinja2, Tailwind CSS & Chart.js.",
    ]
    add_bullets(slide, Inches(1.5), Inches(2.8), Inches(10.3), Inches(3.5), bullets, size=18, color=RGBColor(226, 232, 240))
    add_textbox(slide, Inches(1.2), Inches(6.3), Inches(10.8), Inches(0.5), "Thank You", size=22, bold=True, align=PP_ALIGN.CENTER)


def main():
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H

    add_title_slide(
        prs,
        "FinView — User Flow & Usage Guide",
        "Track · Analyse · Decide — Personal Finance Dashboard Walkthrough",
    )

    add_content_slide(
        prs,
        "Application Overview",
        [
            "FinView (FinanceFlow) is a local personal finance web dashboard.",
            "Users register/login, then manage income and expense transactions.",
            "Data is organized into categories (Food, Health, Housing, etc.).",
            "Visual charts on Dashboard and Reports help analyse spending habits.",
            "All pages share a consistent sidebar navigation layout.",
            "User in demo: Mythri — signed in across all screenshots.",
        ],
    )

    add_section_slide(prs, "User Journey", "From login to financial insights")

    add_flow_slide(prs)

    add_content_slide(
        prs,
        "Step 1 — Authentication",
        [
            "New users visit /register to create an account (username, email, password).",
            "Returning users log in at /login with username/email and password.",
            "On success, a Flask session stores user_id and username.",
            "Unauthenticated users are redirected to login for all protected pages.",
            "After login, user lands on the Dashboard (home page).",
        ],
        note="Auth pages are not shown in screenshots but precede all dashboard views.",
    )

    add_screenshot_slide(
        prs,
        "Step 2 — Dashboard (Home)",
        "dashboard",
        [
            "Landing page after login — monthly financial snapshot.",
            "Summary cards: Total Income ($5,000), Expenses ($310), Net Savings ($4,690), Savings Rate (93.8%).",
            "Donut chart: Spending by Category (Food vs Health for June 2026).",
            "Bar chart: Income vs Expenses for current month.",
            "Recent Transactions table shows latest 5 entries.",
            "Quick action: 'Add Transaction' button (top right).",
            "Usage: Monitor health at a glance before diving into details.",
        ],
    )

    add_screenshot_slide(
        prs,
        "Step 3 — Add Transaction",
        "add_transaction",
        [
            "Accessed via 'Add Transaction' from Dashboard or Transactions page.",
            "Form fields: Type (Income/Expense), Amount, Category, Date, Description.",
            "Category dropdown filters by selected type.",
            "Click 'Save Transaction' → POST to /transactions/add → DB insert.",
            "Cancel returns to previous page without saving.",
            "Usage: Primary data-entry point for all financial records.",
        ],
    )

    add_screenshot_slide(
        prs,
        "Step 4 — Transactions List",
        "transactions",
        [
            "Full list of all active (non-deleted) transactions.",
            "Filter bar: Type, Month, Year, Category → Apply filters.",
            "Summary cards show filtered Income ($96,848), Expenses ($34,542), Net ($62,305).",
            "Paginated table: Date, Description, Category, Amount, Edit link.",
            "'History' button opens deleted items & audit trail.",
            "Edit page allows update or soft-delete with reason.",
            "Usage: Search, review, and manage individual records.",
        ],
    )

    add_screenshot_slide(
        prs,
        "Step 5 — Categories",
        "categories",
        [
            "Manage income and expense category labels.",
            "Left panel: Category cards with transaction count & current total.",
            "Example: Food — 24 transactions — $4,953.00 total.",
            "Delete button removes empty categories (blocked if transactions exist).",
            "Right panel: Add Category form (Name, Type, Color, Icon).",
            "12 default categories seeded on first app startup.",
            "Usage: Organize transactions into meaningful spending groups.",
        ],
    )

    add_screenshot_slide(
        prs,
        "Step 6 — Reports & Analytics",
        "reports",
        [
            "Advanced analysis with custom date range filters.",
            "Date pickers: Start (Jun 2025) to End (Jun 2026) + category multi-select.",
            "Summary: Filtered Income ($32,351), Expenses ($10,439), Net Savings ($21,912), Rate 67.73%.",
            "Line chart: Net Savings Trend over selected months.",
            "Bar chart: Category Breakdown of expenses.",
            "Top Expense Categories list with progress bars.",
            "Usage: Long-term trend analysis and budget planning.",
        ],
    )

    add_screenshot_slide(
        prs,
        "Step 7 — Profile & Settings",
        "settings",
        [
            "Accessed from sidebar → Settings (Account section).",
            "Update username (currently: Mythri).",
            "Email is displayed but not editable on this form.",
            "Change Password: Current, New, Confirm password fields.",
            "Click 'Save changes' → validates current password before update.",
            "Usage: Account maintenance and security management.",
        ],
    )

    add_content_slide(
        prs,
        "Navigation & Common UI Patterns",
        [
            "Sidebar (left): Dashboard, Transactions, Categories, Reports.",
            "Account section (bottom): Signed-in user, Settings, Logout.",
            "Flash toasts: Success/error messages auto-dismiss after 2 seconds.",
            "Color coding: Green = income, Red = expenses, Blue/Purple = savings metrics.",
            "Icons: Lucide icons for sidebar and category badges.",
            "Responsive card layout with Tailwind CSS styling throughout.",
        ],
    )

    add_content_slide(
        prs,
        "Typical Usage Scenarios",
        [
            "Daily: Open Dashboard → check today's spending vs income.",
            "Weekly: Add transactions → filter by week in Transactions page.",
            "Monthly: Review Dashboard savings rate and category donut chart.",
            "Quarterly: Use Reports with 3-month date range for trends.",
            "Setup: Customize categories in Categories page before heavy use.",
            "Maintenance: Update password in Settings; review History for deleted items.",
        ],
    )

    add_summary_slide(prs)

    prs.save(str(OUTPUT))
    print(f"Presentation saved to: {OUTPUT}")


if __name__ == "__main__":
    main()
