from flask import Flask, render_template, request
import os

from analyzer.resume_parser import extract_text_from_file
from analyzer.skill_extractor import extract_skills
from analyzer.job_matcher import calculate_match
from analyzer.ats_analyzer import analyze_ats

from ai.ai_analyzer import generate_ai_analysis


# ==========================================
# FLASK APPLICATION
# ==========================================

app = Flask(__name__)


# ==========================================
# UPLOAD SETTINGS
# ==========================================

UPLOAD_FOLDER = "uploads"

ALLOWED_EXTENSIONS = {
    "pdf",
    "docx"
}

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER


# Create uploads folder if it does not exist

os.makedirs(
    UPLOAD_FOLDER,
    exist_ok=True
)


# ==========================================
# FILE VALIDATION
# ==========================================

def allowed_file(filename):

    return (
        "." in filename
        and
        filename.rsplit(".", 1)[1].lower()
        in ALLOWED_EXTENSIONS
    )


# ==========================================
# HOME PAGE
# ==========================================

@app.route("/")
def home():

    return render_template(
        "index.html"
    )


# ==========================================
# RESUME ANALYSIS
# ==========================================

@app.route(
    "/analyze",
    methods=["POST"]
)
def analyze():

    # --------------------------------------
    # CHECK RESUME FILE
    # --------------------------------------

    if "resume" not in request.files:

        return "Please select a resume."


    resume = request.files["resume"]


    if resume.filename == "":

        return "Please select a resume."


    # --------------------------------------
    # CHECK FILE FORMAT
    # --------------------------------------

    if not allowed_file(
        resume.filename
    ):

        return (
            "Only PDF and DOCX files "
            "are allowed."
        )


    # --------------------------------------
    # GET JOB DESCRIPTION
    # --------------------------------------

    job_description = request.form.get(
        "job_description",
        ""
    ).strip()


    if not job_description:

        return (
            "Please enter a job description."
        )


    # --------------------------------------
    # SAVE RESUME
    # --------------------------------------

    filename = resume.filename

    filepath = os.path.join(
        app.config["UPLOAD_FOLDER"],
        filename
    )


    resume.save(filepath)


    # ======================================
    # ANALYSIS PROCESS
    # ======================================

    try:

        # ----------------------------------
        # STEP 1: EXTRACT RESUME TEXT
        # ----------------------------------

        resume_text = extract_text_from_file(
            filepath
        )


        if not resume_text.strip():

            return (
                "Could not extract text "
                "from the resume."
            )


        # ----------------------------------
        # STEP 2: EXTRACT RESUME SKILLS
        # ----------------------------------

        resume_skills = extract_skills(
            resume_text
        )


        # ----------------------------------
        # STEP 3: EXTRACT JOB SKILLS
        # ----------------------------------

        job_skills = extract_skills(
            job_description
        )


        # ----------------------------------
        # STEP 4: CALCULATE JOB MATCH
        # ----------------------------------

        result = calculate_match(

            resume_skills,

            job_skills,

            resume_text,

            job_description

        )


        # ----------------------------------
        # STEP 5: ATS ANALYSIS
        # ----------------------------------

        ats_result = analyze_ats(
            resume_text
        )


        # ----------------------------------
        # STEP 6: GEMINI AI ANALYSIS
        # ----------------------------------

        ai_analysis = generate_ai_analysis(

            resume_text,

            job_description,

            resume_skills,

            job_skills,

            result

        )


        # ==================================
        # SEND RESULT TO RESULT.HTML
        # ==================================

        return render_template(

            "result.html",

            filename=filename,

            resume_skills=resume_skills,

            job_skills=job_skills,

            result=result,

            ai_analysis=ai_analysis,

            ats_result=ats_result

        )


    # ======================================
    # ERROR HANDLING
    # ======================================

    except Exception as e:

        return (
            "Error while analyzing resume: "
            + str(e)
        )


# ==========================================
# START FLASK SERVER
# ==========================================

if __name__ == "__main__":

    app.run(
        debug=True
    )