from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    Image,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)
from pygments import highlight
from pygments.formatters import ImageFormatter
from pygments.lexers import DockerLexer, JavascriptLexer


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "Online-Bookstore-Kubernetes-Submission.pdf"
SCREENSHOTS = ROOT / "screenshots"


def create_code_screenshot(source: Path, destination: Path, lexer):
    formatter = ImageFormatter(
        style="monokai",
        font_name="Consolas",
        font_size=20,
        line_numbers=True,
        line_number_chars=3,
        image_pad=24,
        line_pad=6,
        image_format="png",
    )
    highlight(source.read_text(encoding="utf-8"), lexer, formatter, outfile=str(destination))


SCREENSHOTS.mkdir(exist_ok=True)
create_code_screenshot(
    ROOT / "frontend" / "src" / "main.jsx",
    SCREENSHOTS / "22-frontend-source-code.png",
    JavascriptLexer(),
)
create_code_screenshot(
    ROOT / "backend" / "src" / "server.js",
    SCREENSHOTS / "23-backend-source-code.png",
    JavascriptLexer(),
)
create_code_screenshot(
    ROOT / "frontend" / "Dockerfile",
    SCREENSHOTS / "24-frontend-dockerfile.png",
    DockerLexer(),
)
create_code_screenshot(
    ROOT / "backend" / "Dockerfile",
    SCREENSHOTS / "25-backend-dockerfile.png",
    DockerLexer(),
)

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(
    name="CoverTitle", parent=styles["Title"], alignment=TA_CENTER,
    textColor=colors.HexColor("#172554"), leading=30, spaceAfter=12,
))
styles.add(ParagraphStyle(
    name="Small", parent=styles["BodyText"], fontSize=8, leading=11,
))
styles.add(ParagraphStyle(
    name="URL", parent=styles["BodyText"], textColor=colors.HexColor("#1d4ed8"),
    fontSize=9, leading=13,
))

doc = SimpleDocTemplate(
    str(OUT), pagesize=A4, rightMargin=17 * mm, leftMargin=17 * mm,
    topMargin=16 * mm, bottomMargin=16 * mm,
    title="Online Bookstore Kubernetes Deployment and Monitoring",
    author="Himanshu Maurya",
)

story = [
    Spacer(1, 23 * mm),
    Paragraph("Online Bookstore", styles["CoverTitle"]),
    Paragraph("Kubernetes Deployment, Monitoring & Verification", styles["Heading2"]),
    Spacer(1, 8 * mm),
    Paragraph("Submission evidence and final implementation review", styles["Heading3"]),
    Spacer(1, 6 * mm),
    Paragraph("<b>Name:</b> Himanshu Maurya", styles["BodyText"]),
    Paragraph("<b>University roll number:</b> 202401100300124", styles["BodyText"]),
    Paragraph("<b>Cluster:</b> Kind (ssed-cluster), namespace bookstore", styles["BodyText"]),
    Paragraph("<b>Fork:</b> https://github.com/Himanshu-maurya-dot/SSED-ESE-Set-A", styles["URL"]),
    Paragraph("<b>Pull request:</b> https://github.com/atindeRR/SSED-ESE-Set-A/pull/22", styles["URL"]),
    Spacer(1, 7 * mm),
    Paragraph("Working local URLs (while Docker/Kind and background forwards are running):", styles["Heading3"]),
    Paragraph('Frontend: <link href="http://localhost:30081">http://localhost:30081</link>', styles["URL"]),
    Paragraph('Prometheus: <link href="http://localhost:30091">http://localhost:30091</link>', styles["URL"]),
    Paragraph('Grafana: <link href="http://localhost:30301">http://localhost:30301</link>', styles["URL"]),
    Paragraph("Grafana demo login: admin / admin (change before any shared/production use)", styles["Small"]),
    Spacer(1, 8 * mm),
    Paragraph(
        "These localhost addresses are host-local, not public internet URLs. The detached "
        "kubectl port-forward processes keep them available after closing this chat/terminal, "
        "but they stop if the computer, Docker Desktop, Kind cluster, or process is stopped.",
        styles["BodyText"],
    ),
    PageBreak(),
    Paragraph("Implementation Review", styles["Heading1"]),
]

review_rows = [
    ["Area", "Final review"],
    ["Frontend + backend", "React frontend and Express/PostgreSQL backend built and running; catalogue and demo order tested."],
    ["Kubernetes", "Namespace, Deployments, Services, ConfigMap, Secret, PVC, NodePort and Ingress manifests present; all app/monitoring pods were Ready; PVC Bound."],
    ["Metrics", "Backend /metrics exports HTTP counters and process metrics; Prometheus backend target UP."],
    ["Dashboard", "Four panels: HTTP request rate, status codes, backend process CPU, backend scrape availability."],
    ["Alert", "Grafana 5xx rule: &gt;5% for 2 minutes, 1-minute interval, minimum traffic &gt;0.05 req/s, no-data OK. Controlled errors activated it at about 46%."],
    ["Registry", "Docker Hub push was denied because usable Docker Hub credentials were unavailable. Images were loaded into Kind and pushed to the local registry localhost:5000; not publicly accessible."],
    ["Limits", "The assignment's container_cpu_usage_seconds_total query returned no series because this Kind setup has no cAdvisor scrape. Dashboard uses backend process_cpu_seconds_total as the available CPU metric. Ingress hostname was not configured/verified; use the working localhost forwards."],
    ["Security", "The sample Kubernetes Secret uses demo credentials. Replace them before any real/shared deployment; the documented Grafana admin password is also the demo default."],
]

review_table = Table(
    [[Paragraph(str(cell), styles["Small"]) for cell in row] for row in review_rows],
    colWidths=[33 * mm, 143 * mm],
    repeatRows=1,
)
review_table.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#172554")),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cbd5e1")),
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f1f5f9")]),
    ("LEFTPADDING", (0, 0), (-1, -1), 6),
    ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ("TOPPADDING", (0, 0), (-1, -1), 6),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
]))
story += [
    review_table,
    Spacer(1, 4 * mm),
    Paragraph("PromQL verification", styles["Heading2"]),
    Paragraph("<b>HTTP rate:</b> sum(rate(http_requests_total[5m]))", styles["Small"]),
    Paragraph("<b>Status counts:</b> sum by(status_code)(http_requests_total)", styles["Small"]),
    Paragraph("<b>CPU panel:</b> sum(rate(process_cpu_seconds_total{job=&quot;bookstore-backend&quot;}[5m]))", styles["Small"]),
    Paragraph("<b>Backend availability:</b> max(up{job=&quot;bookstore-backend&quot;}) = 1", styles["Small"]),
    Paragraph(
        "<b>Provided container CPU query:</b> executed; no data in this cluster because cAdvisor metrics are absent. "
        "This limitation and the available process-CPU substitute are stated above and in README.",
        styles["Small"],
    ),
    PageBreak(),
    Paragraph("Application Input and Output", styles["Heading1"]),
    Paragraph("Input: select a book and click “Place demo order”.", styles["BodyText"]),
]


def add_image(path: Path, caption: str):
    if path.exists():
        story.append(Spacer(1, 3 * mm))
        story.append(Paragraph(caption, styles["Heading3"]))
        img = Image(str(path))
        max_width = 170 * mm
        max_height = 205 * mm
        scale = min(max_width / img.imageWidth, max_height / img.imageHeight, 1)
        img.drawWidth = img.imageWidth * scale
        img.drawHeight = img.imageHeight * scale
        story.append(img)


add_image(SCREENSHOTS / "13-visible-order-input.png", "Book catalogue before the order request")
story.append(PageBreak())
story.append(Paragraph("Successful Demo Order", styles["Heading1"]))
story.append(Paragraph(
    "The backend accepted the order and the UI displayed the generated order ID without relying on a browser alert.",
    styles["BodyText"],
))
add_image(SCREENSHOTS / "14-visible-order-output.png", "Visible order response in the frontend")
story.append(PageBreak())
story.append(Paragraph("Key Application Code", styles["Heading1"]))
story.append(Paragraph(
    "The following source screenshots are taken directly from the submitted application files. "
    "Line numbers make it easy to compare the excerpts with the repository.",
    styles["BodyText"],
))
story.append(Spacer(1, 4 * mm))
story.append(Paragraph("Frontend — React catalogue and demo order", styles["Heading2"]))
story.append(Paragraph(
    "The React component requests <font name=\"Courier\">/api/books</font> when it loads, "
    "keeps the returned catalogue in component state, and renders each book as a card. "
    "Clicking “Place demo order” sends that book’s ID to "
    "<font name=\"Courier\">POST /api/orders</font>. The response message and order ID are "
    "shown inline so the user can see the successful result.",
    styles["BodyText"],
))
add_image(SCREENSHOTS / "22-frontend-source-code.png", "Source screenshot: frontend/src/main.jsx")
story.append(PageBreak())
story.append(Paragraph("Backend — Express API, PostgreSQL and metrics", styles["Heading1"]))
story.append(Paragraph(
    "The backend reads its listening port and PostgreSQL connection string from environment "
    "variables. It initializes the books table and starter catalogue, exposes health/readiness "
    "checks, and serves the catalogue and demo-order endpoints. A Prometheus counter records "
    "requests with method, route and HTTP status labels; "
    "<font name=\"Courier\">/metrics</font> returns that counter together with default process metrics. "
    "The controlled HTTP 500 endpoint is provided for testing the Grafana alert.",
    styles["BodyText"],
))
add_image(SCREENSHOTS / "23-backend-source-code.png", "Source screenshot: backend/src/server.js")
story.append(PageBreak())
story.append(Paragraph("Docker Containerization", styles["Heading1"]))
story.append(Paragraph(
    "The frontend Dockerfile uses a multi-stage build: Node.js installs dependencies and compiles "
    "the Vite app, then a smaller Nginx image serves only the generated static files. This keeps "
    "build tools out of the running frontend container.",
    styles["BodyText"],
))
add_image(SCREENSHOTS / "24-frontend-dockerfile.png", "Dockerfile screenshot: frontend/Dockerfile")
story.append(Spacer(1, 3 * mm))
story.append(Paragraph(
    "The backend Dockerfile uses Node.js Alpine, installs production dependencies only, copies "
    "the application source, and runs as a dedicated non-root user. Its container health check "
    "calls <font name=\"Courier\">/health</font>; the PostgreSQL connection is supplied at runtime "
    "through <font name=\"Courier\">DATABASE_URL</font> rather than being baked into the image.",
    styles["BodyText"],
))
add_image(SCREENSHOTS / "25-backend-dockerfile.png", "Dockerfile screenshot: backend/Dockerfile")
story.append(PageBreak())
story.append(Paragraph("Docker Desktop — Local Image Inventory", styles["Heading1"]))
story.append(Paragraph(
    "This Docker Desktop screenshot shows locally available bookstore-related image tags, "
    "including version 1.0.1, alongside localhost registry entries. The image names are "
    "partially truncated in the captured table. These are local-host images; Docker Hub "
    "publishing was not completed because usable registry credentials were unavailable.",
    styles["BodyText"],
))
add_image(SCREENSHOTS / "26-docker-desktop-local-images.png", "User-provided screenshot: Docker Desktop local image list")
story.append(PageBreak())
story.append(Paragraph("Docker Desktop — Standalone Run Troubleshooting", styles["Heading1"]))
story.append(Paragraph(
    "The next two screenshots are from manual standalone container runs that exited with "
    "errors. They are included transparently as troubleshooting evidence, not as proof of a "
    "healthy application. The final Kubernetes deployment was separately verified with its "
    "application Pods Ready and the backend Prometheus target UP.",
    styles["BodyText"],
))
story.append(Spacer(1, 4 * mm))
story.append(Paragraph("Frontend test container: backend name not resolvable", styles["Heading2"]))
story.append(Paragraph(
    "Nginx reports that it cannot resolve the upstream host <font name=\"Courier\">backend</font>. "
    "That service name is available only on a shared Compose/Kubernetes network; a standalone "
    "<font name=\"Courier\">docker run</font> container does not automatically join that network.",
    styles["BodyText"],
))
add_image(SCREENSHOTS / "27-docker-desktop-frontend-run-error.png", "User-provided Docker Desktop frontend container log (exited)")
story.append(PageBreak())
story.append(Paragraph("Backend test container: PostgreSQL connection refused", styles["Heading1"]))
story.append(Paragraph(
    "The log shows a connection attempt to <font name=\"Courier\">localhost:5432</font> inside "
    "the backend container, where PostgreSQL is not running. The backend must receive a "
    "DATABASE_URL that points to the database service on the shared container/Kubernetes network. "
    "The Kubernetes deployment provides PostgreSQL through its Service DNS name.",
    styles["BodyText"],
))
add_image(SCREENSHOTS / "28-docker-desktop-backend-run-error.png", "User-provided Docker Desktop backend container log (exited)")
story.append(PageBreak())
story.append(Paragraph("Kubernetes and Monitoring Evidence", styles["Heading1"]))
story.append(Paragraph(
    "Kubernetes pod, service, and Bound PVC output is preserved in "
    "screenshots/01-kubernetes-resources.txt in the repository.",
    styles["BodyText"],
))
add_image(SCREENSHOTS / "19-prometheus-target-details-cropped.png", "Prometheus backend scrape target UP")
story.append(PageBreak())
story.append(Paragraph("Grafana dashboard", styles["Heading1"]))
add_image(SCREENSHOTS / "21-grafana-dashboard-top.png", "Live dashboard: HTTP request rate and status codes")
story.append(PageBreak())
add_image(SCREENSHOTS / "20-grafana-dashboard-bottom.png", "Live dashboard: backend process CPU and availability")
story.append(PageBreak())
story.append(Paragraph("Grafana alert test", styles["Heading1"]))
story.append(Paragraph(
    "A paced test sent 60 requests to the controlled HTTP 500 endpoint. The 5-minute 5xx "
    "rate exceeded the 5% threshold while meeting the minimum-traffic guard; the alert entered active state.",
    styles["BodyText"],
))
add_image(SCREENSHOTS / "18-grafana-alert-firing-details-cropped.png", "Grafana alert group showing the firing state")
story.append(PageBreak())
story.append(Paragraph("Submission Notes", styles["Heading1"]))
story.append(Paragraph(
    "Source, Dockerfiles, Kubernetes manifests, Prometheus configuration, Grafana dashboard/alert "
    "exports, query outputs, and screenshots are in the fork. See README.md for reproducible "
    "commands and runtime limitations. The PR contains the requested student identity and task summary.",
    styles["BodyText"],
))
story.append(Spacer(1, 5 * mm))
story.append(Paragraph("Repository: https://github.com/Himanshu-maurya-dot/SSED-ESE-Set-A", styles["URL"]))
story.append(Paragraph("Pull request: https://github.com/atindeRR/SSED-ESE-Set-A/pull/22", styles["URL"]))

doc.build(story)
print(OUT)
