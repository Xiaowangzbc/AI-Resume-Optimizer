import os
from http.client import responses

from click import prompt
from flask import Flask,render_template,request,send_file
from pyexpat.errors import messages
from zhipuai import ZhipuAI
#创建Flask应用对象app
app = Flask(__name__)
#api KEY
client = ZhipuAI(api_key="91e73209c8cc486c961f6ba82a5556b9.piM9HkUIU1VrP7j1")

history = []

#将导出的文件放在'exports'
EXPORT_FOLDER = 'exports'

#如果没有则创建EXPORT_FOLDER
if not os.path.exists(EXPORT_FOLDER):
    os.makedirs(EXPORT_FOLDER)

def  optimize_resume(content):
    prompt = f"""
    你是一位专业的HR 和 AI 简历优化专家。
    请帮我完成一下任务，
    1.分析简历问题
    2.优化简历表达
    3.给出改进建议
    4.输出更专业的版本
    简历内容：
    
    {content}
    """
    response = client.chat.completions.create(
        model = "glm-4-flash",
        messages=[
            {
                "role":"user",
                "content": prompt
            }
        ]
    )
    return response.choices[0].message.content
@app.route("/",methods=["POST","GET"])
def index():
    result = ""
    if request.method == "POST":
        resume_text = request.form.get("resume")
        if resume_text.strip():
            result = optimize_resume(resume_text)

            history.append(
                {
                    "resume":resume_text,
                    "result":result
                }

            )
    return  render_template(
        "index.html",
        result=result,
        history=history[::-1]

    )
app.route("/export")
def export_file():
    if not history:
        return "暂无内容"
    latest = history[-1]
    file_path = os.path.join(EXPORT_FOLDER,"optimized_resume.txt")
    with open(file_path,"w",encoding="utf-8") as f:
        f.write("原始简历：\n")
        f.write(latest["resume"])
        f.write("\n\n")
        f.write("AI 优化结果:\n")
        f.write(latest["result"])
    return send_file(file_path,as_attachment=True)
if __name__=="__main__":
    app.run(debug=True)




