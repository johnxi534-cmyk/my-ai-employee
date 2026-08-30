import os
import pandas as pd
import streamlit as st
from PIL import Image
from google import genai

# ==========================================
# 1. إعدادات الصفحة
# ==========================================
st.set_page_config(page_title="الموظف الشامل الذكي", page_icon="🤖", layout="wide")
st.title("🤖 الموظف الافتراضي الشامل (دردشة + صور + ملفات Excel)")

# حفظ سجل المحادثة
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "أهلاً بك! أنا موظفك الافتراضي. أدخل مفتاح الـ API في الشريط الجانبي للبدء، ثم يمكنك رفع الصور، ملفات Excel، أو إجراء أي دردشة!"}
    ]

# ==========================================
# 2. الشريط الجانبي (إدخال المفتاح والمرفقات)
# ==========================================
with st.sidebar:
    st.header("🔑 إعدادات المفتاح")
    
    # مكان إدخال المفتاح مباشرة داخل التطبيق
    user_api_key = st.text_input(
        "أدخل مفتاح Google Gemini API:", 
        type="password", 
        help="احصل على المفتاح مجاناً من موقع Google AI Studio"
    )
    
    st.markdown("---")
    st.header("⚙️ مرفقات الموظف")
    
    # خيار رفع الصور
    uploaded_image = st.file_uploader("📷 أرسل صورة (فاتورة / جدول / شاشة)", type=["jpg", "png", "jpeg"])
    
    # خيار رفع ملفات الـ Excel أو CSV
    uploaded_file = st.file_uploader("📊 أرسل ملف Excel أو CSV", type=["xlsx", "xls", "csv"])
    
    st.markdown("---")
    st.info("💡 أدخل المفتاح، ارفع المرفقات، ثم اكتب أمرك في الشات مباشرة.")

# ==========================================
# 3. عرض سجل المحادثة (الدردشة)
# ==========================================
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

# ==========================================
# 4. استقبال أوامر الشات وتنفيذها
# ==========================================
user_input = st.chat_input("اكتب أمرك هنا... (مثال: حول الصورة لجدول، عدل ملف الإكسل، حلل البيانات)")

if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.write(user_input)

    with st.chat_message("assistant"):
        with st.spinner("⏳ الموظف يعمل على تنفيذ أمرك..."):
            
            # التحقق من وجود المفتاح المدخل
            if not user_api_key:
                st.error("❌ يرجى إدخال مفتاح API الخاص بـ Gemini في الشريط الجانبي أولاً للبدء.")
            else:
                try:
                    # تهيئة عميل الذكاء الاصطناعي بالمفتاح المدخل وتعيين اسم النموذج الجديد
                    client = genai.Client(api_key=user_api_key)
                    MODEL_NAME = 'gemini-3.6-flash'
                    
                    # --- الحالة 1: رفع صورة ---
                    if uploaded_image:
                        image = Image.open(uploaded_image)
                        
                        prompt = f"""
                        أنت موظف ذكي متخصص. استجب لطلب المستخدم التالي بناءً على الصورة المرفقة:
                        "{user_input}"
                        
                        إذا طلب المستخدم تحويل الصورة إلى جدول أو استخراج بيانات:
                        قم باستخراج البيانات بوضوح وتنظيمها في شكل جدول أو صيغة CSV ليتسنى تحويلها إلى Excel.
                        """
                        
                        response = client.models.generate_content(
                            model=MODEL_NAME,
                            contents=[image, prompt]
                        )
                        
                        output_text = response.text
                        st.write(output_text)
                        st.session_state.messages.append({"role": "assistant", "content": output_text})

                    # --- الحالة 2: رفع ملف Excel / CSV ---
                    elif uploaded_file:
                        if uploaded_file.name.endswith('.csv'):
                            df = pd.read_csv(uploaded_file)
                        else:
                            df = pd.read_excel(uploaded_file)
                            
                        st.markdown("### 📊 البيانات المرفوعة:")
                        st.dataframe(df)
                        
                        excel_context = df.to_string(index=False)
                        
                        prompt = f"""
                        أنت موظف ذكي متكفل ببيانات الـ Excel التالية:
                        
                        --- بداية البيانات ---
                        {excel_context}
                        --- نهاية البيانات ---
                        
                        قام المستخدم بطلب التالي بخصوص هذه البيانات:
                        "{user_input}"
                        
                        قم بمعالجة الطلب، تقديم التحليل، أو كتابة البيانات التراكمية/المعدلة بوضوح وبشكل جدول متكامل.
                        """
                        
                        response = client.models.generate_content(
                            model=MODEL_NAME,
                            contents=prompt
                        )
                        
                        output_text = response.text
                        st.write(output_text)
                        st.session_state.messages.append({"role": "assistant", "content": output_text})

                    # --- الحالة 3: دردشة نصية فقط ---
                    else:
                        response = client.models.generate_content(
                            model=MODEL_NAME,
                            contents=f"أنت موظف افتراضي آلي وشامل. نفذ الطلب التالي بدقة واحترافية: {user_input}"
                        )
                        
                        output_text = response.text
                        st.write(output_text)
                        st.session_state.messages.append({"role": "assistant", "content": output_text})

                except Exception as e:
                    st.error(f"❌ حدث خطأ أثناء معالجة الطلب: {e}")