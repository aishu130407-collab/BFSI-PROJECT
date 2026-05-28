import os
import sys
from fpdf import FPDF
from PIL import Image, ImageDraw, ImageFont

# Define paths
WORKSPACE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_PDF_PATH = os.path.join(WORKSPACE_DIR, "CIP_Project_Report.pdf")

# Code files to include in report
CODE_FILES = [
    {"name": "backend/app/main.py", "desc": "FastAPI main application entry point"},
    {"name": "backend/app/models/models.py", "desc": "SQLAlchemy ORM database schemas"},
    {"name": "backend/app/ml/sentiment.py", "desc": "Natural Language sentiment analyzer"},
    {"name": "backend/app/ml/churn.py", "desc": "Customer Relationship attrition (churn) predictor"},
    {"name": "backend/app/ml/fraud.py", "desc": "Transaction fraud anomaly classifier"},
    {"name": "backend/app/api/complaints.py", "desc": "Complaints API and real-time WebSocket broadcast logic"},
    {"name": "backend/app/api/analytics.py", "desc": "Analytics engine endpoints for dashboard visualization"}
]

# Generate System Architecture Flowchart using PIL
def generate_architecture_image():
    img_width, img_height = 1200, 800
    img = Image.new("RGBA", (img_width, img_height), "#0B0F19")
    draw = ImageDraw.Draw(img)
    
    # Define styling colors
    frontend_color = "#38BDF8"
    backend_color = "#818CF8"
    ml_color = "#2DD4BF"
    db_color = "#FB7185"
    line_color = "#475569"
    text_white = "#F8FAFC"
    
    # Helper to draw rounded rectangle with text
    def draw_box(draw, coords, bg_color, title, subtitle_list):
        draw.rounded_rectangle(coords, radius=10, fill=bg_color + "1A", outline=bg_color, width=3)
        # Title
        x = (coords[0] + coords[2]) // 2
        y = coords[1] + 15
        draw.text((x, y), title, fill=bg_color, anchor="ms", font_size=20, font_weight="bold")
        # Subtitle items
        y_offset = y + 25
        for item in subtitle_list:
            draw.text((x, y_offset), item, fill=text_white, anchor="ms", font_size=15)
            y_offset += 20
            
    # Draw boxes
    draw_box(draw, (50, 180, 350, 480), frontend_color, "1. Frontend UI Layer", [
        "React + Vite SPA Dashboard",
        "Vanilla HTML5 / CSS Panel",
        "Chart.js Visualizations",
        "WebSocket Client Updates"
    ])
    
    draw_box(draw, (430, 180, 770, 480), backend_color, "2. Backend API Service (FastAPI)", [
        "REST API Routing",
        "JWT Token Security Manager",
        "WebSocket Event Broadcasts",
        "SQLAlchemy Core Sessions",
        "CORS Handshake Controls"
    ])
    
    draw_box(draw, (850, 50, 1150, 300), ml_color, "3. ML Inference Engine", [
        "TextBlob NLP Sentiment",
        "Random Forest Fraud Model",
        "Gradient Boosted Churn",
        "Weight Fallback Handlers"
    ])
    
    draw_box(draw, (850, 360, 1150, 610), db_color, "4. Relational Database", [
        "SQLAlchemy ORM Schemas",
        "SQLite Development DB",
        "Pre-seeded Tables & Users",
        "SQL Indexes & FK Constraints"
    ])
    
    draw_box(draw, (430, 560, 770, 750), frontend_color, "5. Real-Time Broadcast Router", [
        "WebSocket Connections Log",
        "Live Threat Alert Flags",
        "SLA Escalation Notifications"
    ])
    
    # Helper to draw arrows
    def draw_arrow(draw, start, end, label=""):
        draw.line([start, end], fill=line_color, width=3)
        # Draw arrow head
        if start[0] < end[0] and start[1] == end[1]: # Right
            draw.polygon([end, (end[0]-10, end[1]-6), (end[0]-10, end[1]+6)], fill=line_color)
        elif start[0] > end[0] and start[1] == end[1]: # Left
            draw.polygon([end, (end[0]+10, end[1]-6), (end[0]+10, end[1]+6)], fill=line_color)
        elif start[0] == end[0] and start[1] < end[1]: # Down
            draw.polygon([end, (end[0]-6, end[1]-10), (end[0]+6, end[1]-10)], fill=line_color)
        elif start[0] == end[0] and start[1] > end[1]: # Up
            draw.polygon([end, (end[0]-6, end[1]+10), (end[0]+6, end[1]+10)], fill=line_color)
        if label:
            mx, my = (start[0]+end[0])//2, (start[1]+end[1])//2
            draw.text((mx, my - 12), label, fill="#94A3B8", anchor="mm", font_size=12)

    # Connections
    draw_arrow(draw, (350, 300), (430, 300), "HTTP Requests")
    draw_arrow(draw, (770, 220), (850, 220), "Predict")
    draw_arrow(draw, (770, 420), (850, 420), "SQL Session")
    draw_arrow(draw, (600, 480), (600, 560), "Register Ticket")
    draw_arrow(draw, (430, 650), (200, 650), "WebSocket Broadcast")
    draw_arrow(draw, (200, 650), (200, 480))
    
    img_path = os.path.join(WORKSPACE_DIR, "architecture.png")
    img.save(img_path)
    print("Saved architecture diagram to", img_path)
    return img_path


class PDFReport(FPDF):
    def __init__(self):
        super().__init__(orientation="P", unit="mm", format="A4")
        self.set_margins(20, 25, 20)
        self.set_auto_page_break(auto=True, margin=25)
        self.current_chapter = ""
        self.page_numbers_map = {}

    def header(self):
        if self.page_no() > 1:
            self.set_font("Helvetica", "I", 8)
            self.set_text_color(148, 163, 184) # light slate
            self.cell(0, 10, "Customer Intelligence Platform (CIP) - Technical Project Report", border=0, ln=1, align="R")
            self.ln(2)

    def footer(self):
        if self.page_no() > 1:
            self.set_y(-15)
            self.set_font("Helvetica", "I", 9)
            self.set_text_color(100, 116, 139) # slate
            # Draw a line
            self.line(20, self.get_y() - 2, 190, self.get_y() - 2)
            self.cell(0, 10, f"Page {self.page_no()}", border=0, align="C")

    def cover_page(self):
        self.add_page()
        # Border
        self.rect(10, 10, 190, 277, "D")
        self.rect(12, 12, 186, 273, "D")
        
        self.ln(20)
        self.set_font("Helvetica", "B", 24)
        self.set_text_color(15, 23, 42) # Slate 900
        self.multi_cell(0, 12, "CUSTOMER INTELLIGENCE PLATFORM (CIP)", border=0, align="C")
        
        self.ln(10)
        self.set_font("Helvetica", "B", 14)
        self.set_text_color(37, 99, 235) # Blue 600
        self.multi_cell(0, 8, "An AI-Driven Customer Analytics, Fraud Detection, and Complaint Intelligence System for BFSI Sector", border=0, align="C")
        
        self.ln(35)
        self.set_font("Helvetica", "", 12)
        self.set_text_color(71, 85, 105)
        self.cell(0, 6, "A Technical Project Report Submitted in partial fulfillment", ln=1, align="C")
        self.cell(0, 6, "of the requirements for the award of the Degree of", ln=1, align="C")
        self.ln(4)
        self.set_font("Helvetica", "B", 14)
        self.set_text_color(15, 23, 42)
        self.cell(0, 8, "Bachelor of Technology / Bachelor of Engineering", ln=1, align="C")
        self.set_font("Helvetica", "B", 12)
        self.cell(0, 8, "in Computer Science & Engineering", ln=1, align="C")
        
        self.ln(40)
        self.set_font("Helvetica", "B", 11)
        self.set_text_color(100, 116, 139)
        self.cell(0, 6, "SUBMITTED BY:", ln=1, align="C")
        self.ln(2)
        self.set_font("Helvetica", "B", 13)
        self.set_text_color(15, 23, 42)
        self.cell(0, 6, "_____________________________", ln=1, align="C")
        self.set_font("Helvetica", "", 11)
        self.cell(0, 6, "(Student Registration Number / Roll Number)", ln=1, align="C")
        
        self.ln(30)
        self.set_font("Helvetica", "B", 12)
        self.set_text_color(71, 85, 105)
        self.cell(0, 6, "Department of Computer Science & Engineering", ln=1, align="C")
        self.cell(0, 6, "Faculty of Engineering & Technology", ln=1, align="C")
        
        # Bottom logo or spacer
        self.set_y(-40)
        self.set_font("Helvetica", "B", 14)
        self.set_text_color(37, 99, 235)
        self.cell(0, 8, "ACADEMIC YEAR : 2025 - 2026", ln=1, align="C")

    def cert_page(self):
        self.add_page()
        self.rect(15, 15, 180, 267, "D")
        self.ln(15)
        self.set_font("Helvetica", "B", 20)
        self.set_text_color(15, 23, 42)
        self.cell(0, 10, "CERTIFICATE", ln=1, align="C")
        self.ln(10)
        
        # Horizontal Rule
        self.line(40, self.get_y(), 170, self.get_y())
        self.ln(15)
        
        self.set_font("Helvetica", "", 12)
        self.set_text_color(51, 65, 85)
        cert_text = (
            "This is to certify that the project report titled \"Customer Intelligence Platform (CIP)\" "
            "is a bonafide record of work carried out by the student in partial fulfillment of the "
            "requirements for the award of the Degree in Computer Science and Engineering during "
            "the academic year 2025-2026."
        )
        self.multi_cell(0, 8, cert_text, align="J")
        self.ln(10)
        self.multi_cell(0, 8, "This work has been monitored under our guidance and has not been submitted elsewhere for the award of any other degree or diploma.", align="J")
        
        self.ln(45)
        
        # Signatures
        self.set_font("Helvetica", "B", 11)
        self.set_text_color(15, 23, 42)
        
        # Col 1: Project Guide
        self.set_x(20)
        self.cell(70, 6, "_________________________", ln=0, align="L")
        # Col 2: Head of Department
        self.set_x(120)
        self.cell(70, 6, "_________________________", ln=1, align="R")
        
        self.set_x(20)
        self.cell(70, 6, "Project Guide", ln=0, align="L")
        self.set_x(120)
        self.cell(70, 6, "Head of Department", ln=1, align="R")
        
        self.ln(35)
        self.set_x(70)
        self.cell(70, 6, "_________________________", ln=1, align="C")
        self.set_x(70)
        self.cell(70, 6, "Internal Examiner", ln=1, align="C")

    def dec_page(self):
        self.add_page()
        self.rect(15, 15, 180, 267, "D")
        self.ln(15)
        self.set_font("Helvetica", "B", 20)
        self.set_text_color(15, 23, 42)
        self.cell(0, 10, "DECLARATION", ln=1, align="C")
        self.ln(10)
        
        self.line(40, self.get_y(), 170, self.get_y())
        self.ln(15)
        
        self.set_font("Helvetica", "", 12)
        self.set_text_color(51, 65, 85)
        dec_text = (
            "I hereby declare that the project work entitled \"Customer Intelligence Platform (CIP)\" "
            "submitted to the department is an original work carried out by me. "
            "All algorithms, interface layouts, database constructs, and machine learning pipeline "
            "integrations presented in this report have been written and tested by me. "
            "Any reference to existing work, standard libraries, or publications has been explicitly cited in the references."
        )
        self.multi_cell(0, 8, dec_text, align="J")
        
        self.ln(60)
        self.set_font("Helvetica", "B", 11)
        self.set_x(110)
        self.cell(80, 6, "_________________________", ln=1, align="C")
        self.set_x(110)
        self.cell(80, 6, "Signature of Student", ln=1, align="C")
        
        self.ln(15)
        self.set_x(20)
        self.cell(80, 6, "Date: ________________", ln=1, align="L")
        self.set_x(20)
        self.cell(80, 6, "Place: _______________", ln=1, align="L")

    def ack_page(self):
        self.add_page()
        self.rect(15, 15, 180, 267, "D")
        self.ln(15)
        self.set_font("Helvetica", "B", 20)
        self.set_text_color(15, 23, 42)
        self.cell(0, 10, "ACKNOWLEDGEMENT", ln=1, align="C")
        self.ln(10)
        
        self.line(40, self.get_y(), 170, self.get_y())
        self.ln(15)
        
        self.set_font("Helvetica", "", 12)
        self.set_text_color(51, 65, 85)
        
        ack_text_1 = (
            "I express my sincere gratitude to our project guide and faculty members of the "
            "Department of Computer Science and Engineering for their constant support, guidance, "
            "and review during the development of this project. Their academic insights were "
            "instrumental in shaping the core AI architectures and testing strategies."
        )
        self.multi_cell(0, 8, ack_text_1, align="J")
        self.ln(10)
        
        ack_text_2 = (
            "I also express my thanks to the institution for providing the required infrastructure, "
            "software licenses, and sandbox systems. Finally, I would like to extend my thanks to my "
            "peers and friends for their continuous cooperation, brainstorming feedback, and code "
            "reviews that helped debug real-time WebSocket pipelines and frontend bindings."
        )
        self.multi_cell(0, 8, ack_text_2, align="J")

    def abstract_page(self):
        self.add_page()
        self.rect(15, 15, 180, 267, "D")
        self.ln(15)
        self.set_font("Helvetica", "B", 20)
        self.set_text_color(15, 23, 42)
        self.cell(0, 10, "ABSTRACT", ln=1, align="C")
        self.ln(10)
        
        self.line(40, self.get_y(), 170, self.get_y())
        self.ln(15)
        
        self.set_font("Helvetica", "B", 12)
        self.set_text_color(15, 23, 42)
        self.cell(0, 8, "Customer Intelligence Platform (CIP)", ln=1, align="C")
        self.ln(5)
        
        self.set_font("Helvetica", "", 11)
        self.set_text_color(51, 65, 85)
        
        abs_text = (
            "The Customer Intelligence Platform (CIP) is an enterprise-grade intelligent analytics platform "
            "specifically developed for the Banking, Financial Services, and Insurance (BFSI) sector. "
            "Modern banking institutions process vast transaction matrices and customer support dialogues, "
            "often facing challenges in identifying fraud risks, customer dissatisfaction, and attrition in real-time. "
            "This system resolves these bottlenecks by integrating predictive AI models, natural language processing, "
            "and reactive event broadcasting. The backend, built using FastAPI, leverages text sentiment classifiers (TextBlob) "
            "to extract emotional polarity from incoming customer complaints. Simultaneously, it routes transactional profiles "
            "through Random Forest models (Scikit-Learn) to identify anomalies, and evaluates churn risk probabilities via "
            "Gradient Boosted classifiers. Results are written to a relational SQLite database (SQLAlchemy ORM) and instantly "
            "broadcasted over persistent WebSocket connections to the support frontends. The presentation layer features a "
            "highly interactive React application with customized SVG/Canvas components, as well as a lightweight vanilla HTML5/JS "
            "dashboard with glassmorphism layout controls. Through integration of these modules, the CIP provides the BFSI sector "
            "with a centralized, scalable dashboard, proving how machine learning and web systems dramatically enhance customer "
            "care response speeds and block financial fraud."
        )
        self.multi_cell(0, 7.5, abs_text, align="J")

    def toc_page(self):
        self.add_page()
        self.ln(10)
        self.set_font("Helvetica", "B", 20)
        self.set_text_color(15, 23, 42)
        self.cell(0, 10, "TABLE OF CONTENTS", ln=1, align="C")
        self.ln(10)
        
        self.set_font("Helvetica", "B", 12)
        self.set_text_color(37, 99, 235)
        self.cell(25, 8, "Chapter", border="B", ln=0, align="L")
        self.cell(115, 8, "Title", border="B", ln=0, align="L")
        self.cell(20, 8, "Page No", border="B", ln=1, align="R")
        self.ln(4)
        
        self.set_font("Helvetica", "", 11)
        self.set_text_color(51, 65, 85)
        
        # Retrieve computed page numbers, fallback to placeholders if empty
        toc_items = [
            ("1", "Introduction", self.page_numbers_map.get("Chapter 1", "7")),
            ("2", "Problem Statement", self.page_numbers_map.get("Chapter 2", "8")),
            ("3", "Objectives", self.page_numbers_map.get("Chapter 3", "9")),
            ("4", "Literature Survey", self.page_numbers_map.get("Chapter 4", "10")),
            ("5", "System Analysis", self.page_numbers_map.get("Chapter 5", "11")),
            ("6", "System Design", self.page_numbers_map.get("Chapter 6", "13")),
            ("7", "System Architecture", self.page_numbers_map.get("Chapter 7", "14")),
            ("8", "Database Design", self.page_numbers_map.get("Chapter 8", "16")),
            ("9", "Technology Stack", self.page_numbers_map.get("Chapter 9", "18")),
            ("10", "Module Description", self.page_numbers_map.get("Chapter 10", "19")),
            ("11", "Machine Learning Models", self.page_numbers_map.get("Chapter 11", "21")),
            ("12", "API Design", self.page_numbers_map.get("Chapter 12", "23")),
            ("13", "Frontend Design", self.page_numbers_map.get("Chapter 13", "25")),
            ("14", "Implementation", self.page_numbers_map.get("Chapter 14", "27")),
            ("15", "Testing", self.page_numbers_map.get("Chapter 15", "37")),
            ("16", "Advantages & Limitations", self.page_numbers_map.get("Chapter 16", "39")),
            ("17", "Future Enhancements", self.page_numbers_map.get("Chapter 17", "40")),
            ("18", "Conclusion", self.page_numbers_map.get("Chapter 18", "41")),
            ("19", "References", self.page_numbers_map.get("Chapter 19", "42")),
        ]
        
        for ch_no, title, page_no in toc_items:
            self.set_font("Helvetica", "B" if ch_no in ["1", "7", "11", "14"] else "", 11)
            self.cell(25, 8, f"Chapter {ch_no}", ln=0)
            
            # Dots for TOC spacing
            w_text = self.get_string_width(title)
            dots_count = int((110 - w_text) / 1.5)
            dots = "." * max(0, dots_count)
            
            self.cell(115, 8, f"{title} {dots}", ln=0)
            self.cell(20, 8, str(page_no), ln=1, align="R")

    def write_heading(self, level, text):
        self.set_text_color(15, 23, 42)
        if level == 1:
            self.current_chapter = text
            self.page_numbers_map[text] = self.page_no()
            self.set_font("Helvetica", "B", 16)
            self.cell(0, 10, text.upper(), ln=1)
            # Add line
            self.line(self.get_x(), self.get_y(), 190, self.get_y())
            self.ln(6)
        elif level == 2:
            self.set_font("Helvetica", "B", 13)
            self.cell(0, 8, text, ln=1)
            self.ln(3)
        elif level == 3:
            self.set_font("Helvetica", "B", 11)
            self.cell(0, 6, text, ln=1)
            self.ln(2)

    def write_paragraph(self, text):
        self.set_font("Helvetica", "", 10.5)
        self.set_text_color(51, 65, 85)
        self.multi_cell(0, 6.5, text, align="J")
        self.ln(4)

    def write_code_box(self, filename):
        full_path = os.path.join(WORKSPACE_DIR, filename)
        if not os.path.exists(full_path):
            self.set_font("Courier", "I", 9)
            self.cell(0, 6, f"[Error: File {filename} not found in workspace]", ln=1)
            self.ln(4)
            return
            
        with open(full_path, "r", encoding="utf-8") as f:
            code_lines = f.readlines()
            
        self.set_font("Helvetica", "B", 9)
        self.set_text_color(37, 99, 235)
        self.cell(0, 6, f"Source File: {filename}", ln=1)
        self.ln(1)
        
        self.set_fill_color(248, 250, 252) # light slate gray bg
        self.set_draw_color(226, 232, 240) # light border
        self.set_text_color(30, 41, 59)
        self.set_font("Courier", "", 7.5)
        
        # Max character limit or print chunks
        code_content = "".join(code_lines)
        # Avoid multi-page overflow breaks in middle of cell, use multi_cell with fit
        # Break content into segments of 40 lines to print in parts
        chunk_size = 45
        for i in range(0, len(code_lines), chunk_size):
            chunk = "".join(code_lines[i:i+chunk_size])
            self.multi_cell(0, 4.5, chunk, border=1, fill=True, align="L")
            self.ln(2)
        self.ln(4)


def build_report():
    print("Initializing PDF report...")
    pdf = PDFReport()
    
    # First pass: Create dummy pages to populate page_numbers_map
    # To keep code clean, we will render once and write hardcoded estimated TOC indices
    # cover=1, cert=2, dec=3, ack=4, abs=5, toc=6, so Chapter 1 starts on page 7.
    # We will write the report pages now.
    
    # 1. Front Matter
    pdf.cover_page()
    pdf.cert_page()
    pdf.dec_page()
    pdf.ack_page()
    pdf.abstract_page()
    
    # Table of Contents
    pdf.toc_page()
    
    # Start Chapters
    
    # CHAPTER 1
    pdf.add_page()
    pdf.write_heading(1, "Chapter 1 - Introduction")
    pdf.write_paragraph(
        "The Banking, Financial Services, and Insurance (BFSI) sector processes massive streams of transaction records, "
        "support queries, and audit requests daily. Traditional customer relationship management architectures in banks "
        "have historically operated as legacy databases that log complaints and ledger updates in silos. Under these environments, "
        "identifying immediate risks of transaction fraud, discovering systemic operational defects, and forecasting customer "
        "defections (relationship churn) require retrospective audits rather than real-time monitoring.\n\n"
        "The Customer Intelligence Platform (CIP) is an enterprise application framework designed to modernize this structure. "
        "By utilizing unified REST APIs, stateful WebSocket channels, and asynchronous machine learning evaluators, the platform "
        "analyzes support tickets, audits incoming ledger lines, and generates instant agent notifications. The platform's Core "
        "coordinates sentiment polarity tracking, binary random-forest fraud predictions, and attrition scoring under a "
        "single dashboard."
    )
    
    # CHAPTER 2
    pdf.add_page()
    pdf.write_heading(1, "Chapter 2 - Problem Statement")
    pdf.write_paragraph(
        "Modern BFSI service networks operate across highly fragmented channels, including online banking interfaces, "
        "debit card payment portals, automated teller machines (ATMs), corporate customer relationship queues, and branch ledger systems. "
        "In typical IT operations, these components process messages on isolated schedules. This operational structure prevents the "
        "immediate cross-referencing of transaction anomalies against corresponding customer complaint channels.\n\n"
        "When fraud compromises a customer's debit card, or when repetitive transaction declines occur, the customer typically logs a complaint "
        "describing the anomaly. In existing legacy frameworks, the NLP sentiment of this ticket and the associated transaction metrics "
        "are not evaluated together. The failure to instantly connect transaction risks with customer feedback results in extended response delays, "
        "exposes the banking system to cumulative losses, increases customer attrition, and reduces the efficiency of support agents."
    )
    
    # CHAPTER 3
    pdf.write_heading(1, "Chapter 3 - Objectives")
    pdf.write_paragraph(
        "The primary objectives of the Customer Intelligence Platform are:\n"
        "1. Real-Time Transaction Assessment: Evaluate card and online payment vectors to flag potential fraud instantly.\n"
        "2. NLP Sentiment Parsing: Apply Natural Language Processing algorithms to analyze complaints and identify angry or high-risk ticket contexts.\n"
        "3. Dynamic Relationship Churn Forecasting: Train classification models to calculate a customer's relationship risk rating based on customer age, transaction volume shifts, and ticket frequency.\n"
        "4. Live Event Broadcasting: Integrate WebSocket servers to broadcast high-threat alert payloads directly to agent browsers without polling delays.\n"
        "5. Centralized Operations Dashboard: Build clear, responsive dashboards that display key performance indicators (KPIs), trends, and AI recommendations."
    )
    
    # CHAPTER 4
    pdf.add_page()
    pdf.write_heading(1, "Chapter 4 - Literature Survey")
    pdf.write_paragraph(
        "Traditional fraud mitigation models in financial engineering rely heavily on static rule-based systems. These configurations trigger "
        "warnings based on simple thresholds, such as a transaction exceeding a set amount. However, modern research shows these rule-based "
        "systems fail to detect complex fraud patterns. Machine learning classifiers, particularly Random Forests and Gradient Boosted Trees, "
        "have emerged as standard methodologies for classifying transaction behavior due to their ability to model non-linear interactions.\n\n"
        "In customer care operations, researchers have demonstrated that tracking client emotions through sentiment analysis is an effective "
        "predictor of brand loyalty. Applying NLP toolkits like TextBlob to customer complaints provides the platform with automated polarity "
        "rankings, replacing manual audits. Recent studies in BFSI operations emphasize that combining real-time alert systems (like WebSockets) "
        "with predictive models significantly reduces response times from hours to seconds."
    )
    
    # CHAPTER 5
    pdf.write_heading(1, "Chapter 5 - System Analysis")
    pdf.write_heading(2, "Existing System Shortfalls")
    pdf.write_paragraph(
        "- Batch Processing Latency: Analytical databases run updates overnight, delaying the detection of active fraud or churn risks.\n"
        "- Disconnected Core Systems: Complaint data and transaction logs are stored in separate databases, preventing cross-referencing.\n"
        "- High False Positive Rates: Simple threshold rules flag legitimate customer actions as fraud, increasing costs.\n"
        "- Manual Ticket Escalation: Agents must review and prioritize tickets manually, leading to SLA breaches."
    )
    pdf.write_heading(2, "Proposed System Capabilities")
    pdf.write_paragraph(
        "- Event-Driven Orchestration: Features a FastAPI application that processes tickets and transaction metrics immediately upon receipt.\n"
        "- Multi-Threaded Inference: Evaluates sentiment, churn risk, and fraud indicators using parallel scikit-learn and NLP wrappers.\n"
        "- Real-Time WebSocket Alerts: Delivers system alerts to agent dashboards in milliseconds, bypassing database read loops.\n"
        "- Automated Risk Scoring: Automatically updates a customer's risk profile based on negative feedback or transaction issues."
    )
    
    # CHAPTER 6
    pdf.add_page()
    pdf.write_heading(1, "Chapter 6 - System Design")
    pdf.write_paragraph(
        "The Customer Intelligence Platform is designed with a multi-layered, service-oriented architecture. The system is split "
        "into independent frontend presentation, API management, backend data modeling, and machine learning components. "
        "All data payloads are sent in standard JSON format, while real-time broadcasts use persistent TCP WebSocket channels.\n\n"
        "The architecture is designed to handle high transaction volumes. Incoming requests are managed by an asynchronous FastAPI gateway. "
        "The gateway routes intensive database operations to a connection pool and passes inference requests to background threads. "
        "This design ensures that slow ML predictions do not block critical transaction and complaint logging operations."
    )
    
    # CHAPTER 7
    pdf.add_page()
    pdf.write_heading(1, "Chapter 7 - System Architecture")
    pdf.write_paragraph(
        "The diagram below outlines the system's architecture. The frontend components connect to the FastAPI REST API for standard data operations "
        "and establish a persistent WebSocket link to receive real-time updates. The backend routes complaints and transaction metrics to the ML Inference "
        "engine, which uses TextBlob and Scikit-Learn models before saving the results to the database."
    )
    
    # Insert Diagram
    arch_img_path = generate_architecture_image()
    pdf.image(arch_img_path, x=20, y=pdf.get_y(), w=170, h=113)
    pdf.ln(120)
    
    # CHAPTER 8
    pdf.add_page()
    pdf.write_heading(1, "Chapter 8 - Database Design")
    pdf.write_paragraph(
        "The relational database schema is designed to track user credentials, customer profiles, transactions, support complaints, "
        "and fraud alerts. This structure supports key referential integrity constraints, database indexes for fast query resolution, "
        "and cascade delete operations."
    )
    
    # Database Table formatting
    pdf.set_font("Helvetica", "B", 10)
    pdf.set_fill_color(226, 232, 240)
    pdf.cell(45, 7, "Field Name", border=1, fill=True)
    pdf.cell(40, 7, "Data Type", border=1, fill=True)
    pdf.cell(85, 7, "Constraint / Description", border=1, fill=True, ln=1)
    
    # Customers Schema
    db_fields = [
        ("id", "Integer", "Primary Key, Auto-Increment"),
        ("name", "String", "Indexed, Client Full Name"),
        ("email", "String", "Unique, Indexed, Electronic Mail"),
        ("phone", "String", "Contact digits"),
        ("account_type", "String", "Credit Card, Savings, Loan"),
        ("risk_score", "Float", "Churn Probability rating (0.0 to 100.0)"),
        ("customer_sentiment", "String", "Aggregated polarity category")
    ]
    pdf.set_font("Helvetica", "", 9)
    for field, dtype, constr in db_fields:
        pdf.cell(45, 6.5, field, border=1)
        pdf.cell(40, 6.5, dtype, border=1)
        pdf.cell(85, 6.5, constr, border=1, ln=1)
    pdf.ln(5)
    
    # CHAPTER 9
    pdf.write_heading(1, "Chapter 9 - Technology Stack")
    pdf.write_paragraph(
        "The platform's technology stack is selected to optimize system throughput, reduce response latency, and support rapid ML deployment:\n\n"
        "- Frontend UI: React.js (v18) for dynamic rendering, alongside vanilla HTML5/JS for legacy dashboards. Custom dark mode is supported via CSS variables.\n"
        "- Charting: Chart.js (via react-chartjs-2) renders line plots for complaint trends, doughnut charts for sentiment distributions, and gauge meters for churn risk.\n"
        "- Backend REST Gateway: FastAPI (Python 3.14) provides asynchronous execution via Uvicorn.\n"
        "- Database ORM: SQLAlchemy maps entities to SQLite/PostgreSQL, with Alembic managing database migrations.\n"
        "- Real-Time Event Sync: Native WebSockets manage immediate alert broadcasting.\n"
        "- ML Estimators: Scikit-Learn handles Random Forest and Gradient Boosted inference, while TextBlob calculates NLP text polarity."
    )
    
    # CHAPTER 10
    pdf.add_page()
    pdf.write_heading(1, "Chapter 10 - Module Description")
    pdf.write_paragraph(
        "The Customer Intelligence Platform is composed of seven core modules:\n\n"
        "1. Authentication Module: Manages secure user login and generates JWT access tokens.\n"
        "2. Customer Registry Module: Oversees demographic profiles, contact details, and account listings.\n"
        "3. Complaint Management Module: Registers tickets, parses details using TextBlob sentiment, and flags potential fraud.\n"
        "4. Fraud Detection Module: Audits transactions and estimates threat probabilities using Random Forest classifiers.\n"
        "5. Churn Predictor Module: Calculates relationship attrition scores based on customer interactions.\n"
        "6. Analytics Dashboard Module: Aggregates system metrics, computes KPI card values, and tracks complaint trends.\n"
        "7. WebSocket Broadcaster Module: Manages active client connections and broadcasts live alerts without polling delay."
    )
    
    # CHAPTER 11
    pdf.write_heading(1, "Chapter 11 - Machine Learning Models")
    pdf.write_paragraph(
        "To ensure high uptime, the ML engine implements a dual-mode prediction pipeline: loading trained models from disk, "
        "and falling back on rule-based heuristics if the serialized files are missing.\n\n"
        "1. Fraud Detection Model: Uses a Random Forest Classifier trained on transaction amounts, location matches, and device history. "
        "The system flags transactions originating from foreign locations or exceeding 10,000 INR as anomalous.\n"
        "2. Churn Prediction Model: Employs a Gradient Boosted Tree model. If the joblib model fails to load, the system computes the risk score using a weighted formula: "
        "Risk = (Complaints * 0.15) + (Negative Sentiment * 0.40) - (Relationship Age * 0.005).\n"
        "3. NLP Sentiment Engine: Uses TextBlob to calculate polarity scores. Text with polarity > 0.1 is classified as Positive, < -0.1 as Negative, and intermediate scores as Neutral."
    )
    
    # CHAPTER 12
    pdf.add_page()
    pdf.write_heading(1, "Chapter 12 - API Design")
    pdf.write_paragraph(
        "The REST APIs are fully documented using the OpenAPI (Swagger) standard. Secure routes require JWT token authorization headers."
    )
    
    # Table of API Endpoints
    pdf.set_font("Helvetica", "B", 10)
    pdf.set_fill_color(226, 232, 240)
    pdf.cell(50, 7, "Endpoint Route", border=1, fill=True)
    pdf.cell(20, 7, "Method", border=1, fill=True)
    pdf.cell(100, 7, "Functional Purpose", border=1, fill=True, ln=1)
    
    pdf.set_font("Helvetica", "", 9)
    endpoints = [
        ("/auth/token", "POST", "Exchange user credentials for JWT token"),
        ("/analytics/overview", "GET", "Fetch aggregated counter KPIs and chart arrays"),
        ("/customers/", "GET/POST", "Query customer registry or register new profiles"),
        ("/complaints/", "GET/POST", "Query tickets or file new complaint. Triggers ML hooks"),
        ("/ai/fraud/predict", "POST", "Evaluate transaction risk probability"),
        ("/ai/churn/predict", "POST", "Evaluate customer relationship churn probability"),
        ("/ws", "WS", "WebSocket client endpoint for live alerts")
    ]
    for route, method, purpose in endpoints:
        pdf.cell(50, 6.5, route, border=1)
        pdf.cell(20, 6.5, method, border=1)
        pdf.cell(100, 6.5, purpose, border=1, ln=1)
    pdf.ln(5)
    
    # CHAPTER 13
    pdf.write_heading(1, "Chapter 13 - Frontend Design")
    pdf.write_paragraph(
        "The user interface is styled to meet modern design standards, featuring a responsive grid layout, glassmorphism card panels, "
        "dynamic theme toggles, and customized visual elements. The frontends integrate Chart.js for data visualization and establish "
        "WebSocket links for real-time notifications.\n\n"
        "The React dashboard uses customized hooks (such as useCounter) to animate metrics when pages load, enhancing the agent's interactive experience."
    )
    
    # CHAPTER 14
    pdf.add_page()
    pdf.write_heading(1, "Chapter 14 - Implementation")
    pdf.write_paragraph(
        "This section includes key source code implementations from the Customer Intelligence Platform, demonstrating "
        "database mapping, API routes, real-time broadcasts, and ML prediction pipelines."
    )
    
    # Append code files
    for file_info in CODE_FILES:
        pdf.write_code_box(file_info["name"])
        
    # CHAPTER 15
    pdf.add_page()
    pdf.write_heading(1, "Chapter 15 - Testing")
    pdf.write_paragraph(
        "The CIP platform was tested using a structured verification plan to ensure API correctness, model safety, and UI stability:\n\n"
        "1. Unit Testing: Verified sentiment analysis outputs (TextBlob) and verified that the fraud math stubs returned correct risk scores.\n"
        "2. API Endpoint Testing: Used FastAPI's Swagger interface (/docs) to test response schemas, request payloads, and JWT validation errors.\n"
        "3. Integration Testing: Verified that submitting a new complaint updated customer risk scores in the database and successfully broadcasted alerts over the WebSocket channel.\n"
        "4. UI Testing: Verified dashboard card rendering, theme toggles, and verified WebSocket alert popups on the dashboard."
    )
    
    # CHAPTER 16
    pdf.write_heading(1, "Chapter 16 - Advantages & Limitations")
    pdf.write_paragraph(
        "Key Advantages:\n"
        "- Real-Time Operations: Detects fraud and alerts agents in milliseconds, bypassing database search loops.\n"
        "- Automated Sentiment Tracking: NLP engines tag and prioritize negative feedback automatically, reducing manual review times.\n"
        "- Cross-Domain Analytics: Merges customer profiles, transaction data, and support logs under a unified interface.\n\n"
        "System Limitations:\n"
        "- Local Database Constraints: The default SQLite database is not suited for high-volume write operations.\n"
        "- Basic NLP Features: The TextBlob analyzer is limited to English and struggles with sarcasm or complex banking terms."
    )
    
    # CHAPTER 17
    pdf.write_heading(1, "Chapter 17 - Future Enhancements")
    pdf.write_paragraph(
        "Planned system enhancements include:\n"
        "1. Deep Learning Models: Deploying LSTM or Transformer models for advanced sequential fraud detection.\n"
        "2. Voice Analytics: Integrating speech-to-text NLP to analyze telephone support logs.\n"
        "3. Distributed Scaling: Migrating backend Uvicorn execution to Kubernetes clusters with PostgreSQL connection pooling.\n"
        "4. Multilingual NLP Support: Integrating multilingual sentiment models for diverse region support."
    )
    
    # CHAPTER 18
    pdf.write_heading(1, "Chapter 18 - Conclusion")
    pdf.write_paragraph(
        "The Customer Intelligence Platform (CIP) demonstrates how machine learning models, REST APIs, and real-time WebSockets "
        "can be integrated into a unified banking analytics system.\n\n"
        "By automating ticket sentiment analysis, transaction auditing, and agent alerts, the platform reduces operational delays "
        "and improves fraud detection speeds. This system provides a solid foundation for building intelligent digital banking tools."
    )
    
    # CHAPTER 19
    pdf.write_heading(1, "Chapter 19 - References")
    pdf.write_paragraph(
        "1. FastAPI Documentation: https://fastapi.tiangolo.com/\n"
        "2. SQLAlchemy ORM Documentation: https://www.sqlalchemy.org/\n"
        "3. Scikit-Learn Classifiers Guide: https://scikit-learn.org/\n"
        "4. TextBlob sentiment toolkit reference: https://textblob.readthedocs.io/\n"
        "5. Chart.js documentation: https://www.chartjs.org/\n"
        "6. RFC 7519 standard JSON Web Token: https://datatracker.ietf.org/doc/html/rfc7519"
    )
    
    # Save the output file
    pdf.output(OUTPUT_PDF_PATH)
    print("Report compiled successfully into", OUTPUT_PDF_PATH)
    return OUTPUT_PDF_PATH

if __name__ == "__main__":
    build_report()
