import streamlit as st
import sqlite3
import pandas as pd
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
import os

# Database setup
def init_db():
    conn = sqlite3.connect('seminar_bookings.db')
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT NOT NULL,
            booking_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            attendance_status TEXT DEFAULT 'confirmed'
        )
    ''')
    conn.commit()
    conn.close()

# Email configuration
def send_booking_notification(booking_details):
    sender_email = "opokuthecreative@gmail.com"  # Replace with your email
    sender_password = "vmtknbjzyebqkikg"  # Replace with your app password
    receiver_email = "opokuthecreative@gmail.com"
    
    subject = "New Seminar Booking - Kristo Asafo Mission"
    
    body = f"""
    New Booking Details:
    
    Name: {booking_details['name']}
    Email: {booking_details['email']}
    Phone: {booking_details['phone']}
    Booking Time: {booking_details['booking_time']}
    
    Total bookings so far: {booking_details['total_bookings']}
    
    -- From KY Paradigm Seminar Booking System
    """
    
    try:
        msg = MIMEMultipart()
        msg['From'] = sender_email
        msg['To'] = receiver_email
        msg['Subject'] = subject
        msg.attach(MIMEText(body, 'plain'))
        
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(sender_email, sender_password)
        server.send_message(msg)
        server.quit()
        return True
    except Exception as e:
        st.error(f"Failed to send email notification: {str(e)}")
        return False

# Save booking to database
def save_booking(name, email, phone):
    conn = sqlite3.connect('seminar_bookings.db')
    c = conn.cursor()
    c.execute('''
        INSERT INTO bookings (name, email, phone, booking_date)
        VALUES (?, ?, ?, ?)
    ''', (name, email, phone, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit()
    conn.close()

# Get total bookings
def get_total_bookings():
    conn = sqlite3.connect('seminar_bookings.db')
    c = conn.cursor()
    c.execute('SELECT COUNT(*) FROM bookings')
    total = c.fetchone()[0]
    conn.close()
    return total

# Get all bookings
def get_all_bookings():
    conn = sqlite3.connect('seminar_bookings.db')
    df = pd.read_sql_query('SELECT * FROM bookings ORDER BY booking_date DESC', conn)
    conn.close()
    return df

# Update attendance status
def update_attendance(booking_id, status):
    conn = sqlite3.connect('seminar_bookings.db')
    c = conn.cursor()
    c.execute('UPDATE bookings SET attendance_status = ? WHERE id = ?', (status, booking_id))
    conn.commit()
    conn.close()

# Main app
def main():
    st.set_page_config(
        page_title="KY Seminar Booking",
        page_icon="🎯",
        layout="wide"
    )
    
    # Initialize database
    init_db()
    
    # Custom CSS
    st.markdown("""
    <style>
    .main-header {
        text-align: center;
        padding: 2rem;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: black;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    .booking-card {
        padding: 2rem;
        border-radius: 10px;
        background-color: #f8f9fa;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    .seminar-details {
        padding: 1.5rem;
        background-color: #000000;
        border-radius: 10px;
        margin-bottom: 1rem;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Header
    st.markdown("""
    <div class="main-header">
        <h1>🎯 CHANGE YOUR PARADIGM, CHANGE YOUR LIFE</h1>
        <h3>KY Seminar 2026</h3>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar with seminar info
    with st.sidebar:
        st.markdown("""
        <div class="seminar-details">
            <h3>📅 Seminar Details</h3>
            <p><strong>Date:</strong> Saturday, 14th Feb, 2026</p>
            <p><strong>Time:</strong> 1:00 PM - 2:30 PM</p>
            <p><strong>Venue:</strong> Kristo Asafo Mission of Ghana, Krofrom Branch Premises</p>
            <p><strong>Presented by:</strong> Youth of Kristo Asafo - Krofrom</p>
            <hr>
            <p><strong>For enquiries:</strong></p>
            <p>📞 0508181130 | 0547295376</p>
        </div>
        """, unsafe_allow_html=True)
        
        total_bookings = get_total_bookings()
        st.metric("Total Bookings", total_bookings)
    
    # Main content
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown('<div class="booking-card">', unsafe_allow_html=True)
        st.subheader("📝 Book Your Seat")
        
        with st.form("booking_form"):
            name = st.text_input("Full Name *")
            email = st.text_input("Email Address *")
            phone = st.text_input("Phone Number *")
            
            terms = st.checkbox("I confirm that I will attend the seminar")
            
            submit_button = st.form_submit_button("🎟️ Book Seat Now", use_container_width=True)
            
            if submit_button:
                if not name or not email or not phone:
                    st.error("Please fill in all required fields!")
                elif not terms:
                    st.error("Please confirm your attendance!")
                else:
                    # Save booking
                    save_booking(name, email, phone)
                    
                    # Send email notification
                    booking_details = {
                        'name': name,
                        'email': email,
                        'phone': phone,
                        'booking_time': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        'total_bookings': get_total_bookings()
                    }
                    
                    # Comment this out until you configure email
                    # send_booking_notification(booking_details)
                    
                    st.success("✅ Seat booked successfully! You'll receive a confirmation shortly.")
                    st.balloons()
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div class="booking-card">', unsafe_allow_html=True)
        st.subheader("ℹ️ Why Attend?")
        
        benefits = [
            "✨ Transform your mindset",
            "🚀 Accelerate your future",
            "🎯 Set and achieve goals",
            "💡 Learn from experts",
            "🤝 Network with like-minded youth"
        ]
        
        for benefit in benefits:
            st.markdown(f"- {benefit}")
        
        st.markdown("---")
        st.markdown("**Join us let's accelerate our future together!**")
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Admin section (protected)
    st.markdown("---")
    
    # Simple admin authentication
    admin_password = st.text_input("Admin Access (Enter password to view bookings)", type="password")
    
    if admin_password == "admin123":  # Change this to your preferred password
        st.subheader("📊 Booking Dashboard")
        
        df = get_all_bookings()
        
        if not df.empty:
            # Statistics
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Bookings", len(df))
            with col2:
                confirmed = len(df[df['attendance_status'] == 'confirmed'])
                st.metric("Confirmed", confirmed)
            with col3:
                attended = len(df[df['attendance_status'] == 'attended'])
                st.metric("Attended", attended)
            
            # Display bookings
            st.subheader("Attendee List")
            
            # Add attendance tracking
            df_display = df.copy()
            df_display['booking_date'] = pd.to_datetime(df_display['booking_date']).dt.strftime('%Y-%m-%d %H:%M')
            
            # Create editable table for attendance
            for idx, row in df.iterrows():
                col1, col2, col3, col4, col5 = st.columns([2,2,2,2,1])
                with col1:
                    st.write(row['name'])
                with col2:
                    st.write(row['email'])
                with col3:
                    st.write(row['phone'])
                with col4:
                    st.write(row['booking_date'][:10] if row['booking_date'] else 'N/A')
                with col5:
                    status = st.selectbox(
                        "Status",
                        ['confirmed', 'attended', 'no-show'],
                        index=['confirmed', 'attended', 'no-show'].index(row['attendance_status']),
                        key=f"status_{row['id']}"
                    )
                    if status != row['attendance_status']:
                        update_attendance(row['id'], status)
                        st.rerun()
            
            # Download button for CSV
            csv = df.to_csv(index=False)
            st.download_button(
                label="📥 Download Attendee List (CSV)",
                data=csv,
                file_name=f"seminar_bookings_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv"
            )
        else:
            st.info("No bookings yet.")
    elif admin_password:
        st.error("Incorrect password")

if __name__ == "__main__":
    main()