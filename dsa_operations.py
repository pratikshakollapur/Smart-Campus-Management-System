
import streamlit as st
from database import connect_db

# STACK IMPLEMENTATION

class Stack:

    def __init__(self):
        self.items = []

    def push(self, item):
        self.items.append(item)

    def pop(self):
        if not self.is_empty():
            return self.items.pop()
        return None

    def is_empty(self):
        return len(self.items) == 0

    def display(self):
        return self.items




def stack_operations():

    st.subheader("📢 Complaint Management")

    role = st.session_state.get("user_role")
    student_id = st.session_state.get("student_id")

    if role == "student":

        st.write("Submit your complaint to the campus administration.")

        with st.form("student_complaint_form"):
            complaint = st.text_area("Enter Your Complaint")
            submitted = st.form_submit_button("Submit Complaint")

        if submitted:
            if complaint.strip():
                conn = connect_db()
                conn.execute("""
                    INSERT INTO complaints (student_id, complaint)
                    VALUES (?, ?)
                """, (student_id, complaint.strip()))
                conn.commit()
                conn.close()

                st.success("Complaint submitted successfully!")
                st.rerun()
            else:
                st.warning("Please enter a complaint.")

        st.write("### My Complaints")

        conn = connect_db()
        complaints = conn.execute("""
            SELECT complaint_id, complaint, status, created_at
            FROM complaints
            WHERE student_id = ?
            ORDER BY complaint_id DESC
        """, (student_id,)).fetchall()
        conn.close()

        if complaints:
            for cid, complaint, status, date in complaints:
                st.write(f"**Complaint #{cid}**")
                st.write(complaint)
                st.caption(f"Status: {status} | Submitted: {date}")
                st.divider()
        else:
            st.info("You have not submitted any complaints.")

    elif role == "admin":

        st.write("Manage student complaints. The latest pending complaint is resolved first.")

        conn = connect_db()
        complaints = conn.execute("""
            SELECT complaints.complaint_id,
                   complaints.student_id,
                   students.name,
                   complaints.complaint,
                   complaints.created_at
            FROM complaints
            JOIN students
            ON complaints.student_id = students.student_id
            WHERE complaints.status = 'Pending'
            ORDER BY complaints.complaint_id ASC
        """).fetchall()
        conn.close()

        stack = Stack()

        for item in complaints:
            stack.push(item)

        st.write("### Pending Complaints")

        if stack.is_empty():
            st.info("No pending complaints.")
        else:
            for item in reversed(stack.display()):
                cid, sid, name, complaint, date = item

                st.write(f"**Complaint #{cid} – {name} (ID: {sid})**")
                st.write(complaint)
                st.caption(f"Submitted: {date}")
                st.divider()

            if st.button("Resolve Latest Complaint"):
                latest = stack.pop()

                conn = connect_db()
                conn.execute("""
                    UPDATE complaints
                    SET status = 'Resolved'
                    WHERE complaint_id = ?
                """, (latest[0],))
                conn.commit()
                conn.close()

                st.success("Latest complaint resolved!")
                st.rerun()



# QUEUE IMPLEMENTATION

class Queue:

    def __init__(self):
        self.items = []

    def enqueue(self, item):
        self.items.append(item)

    def dequeue(self):
        if not self.is_empty():
            return self.items.pop(0)
        return None

    def is_empty(self):
        return len(self.items) == 0

    def display(self):
        return self.items




def queue_operations():

    st.subheader("📄 Student Service Requests")

    role = st.session_state.get("user_role")
    student_id = st.session_state.get("student_id")

    if role == "student":

        st.write("Submit a request for campus services.")

        with st.form("student_service_form"):
            request = st.text_area("Enter Your Service Request")
            submitted = st.form_submit_button("Submit Request")

        if submitted:
            if request.strip():
                conn = connect_db()
                conn.execute("""
                    INSERT INTO service_requests (student_id, request)
                    VALUES (?, ?)
                """, (student_id, request.strip()))
                conn.commit()
                conn.close()

                st.success("Service request submitted successfully!")
                st.rerun()
            else:
                st.warning("Please enter a request.")

        st.write("### My Service Requests")

        conn = connect_db()
        requests = conn.execute("""
            SELECT request_id, request, status, created_at
            FROM service_requests
            WHERE student_id = ?
            ORDER BY request_id DESC
        """, (student_id,)).fetchall()
        conn.close()

        if requests:
            for rid, request, status, date in requests:
                st.write(f"**Request #{rid}**")
                st.write(request)
                st.caption(f"Status: {status} | Submitted: {date}")
                st.divider()
        else:
            st.info("You have not submitted any requests.")

    elif role == "admin":

        st.write("Process student requests in the order they were received.")

        conn = connect_db()
        requests = conn.execute("""
            SELECT service_requests.request_id,
                   service_requests.student_id,
                   students.name,
                   service_requests.request,
                   service_requests.created_at
            FROM service_requests
            JOIN students
            ON service_requests.student_id = students.student_id
            WHERE service_requests.status = 'Pending'
            ORDER BY service_requests.request_id ASC
        """).fetchall()
        conn.close()

        queue = Queue()

        for item in requests:
            queue.enqueue(item)

        st.write("### Pending Service Requests")

        if queue.is_empty():
            st.info("No pending service requests.")
        else:
            for item in queue.display():
                rid, sid, name, request, date = item

                st.write(f"**Request #{rid} – {name} (ID: {sid})**")
                st.write(request)
                st.caption(f"Submitted: {date}")
                st.divider()

            if st.button("Process Next Request"):
                next_request = queue.dequeue()

                conn = connect_db()
                conn.execute("""
                    UPDATE service_requests
                    SET status = 'Processed'
                    WHERE request_id = ?
                """, (next_request[0],))
                conn.commit()
                conn.close()

                st.success("Next service request processed!")
                st.rerun()



# BINARY SEARCH TREE IMPLEMENTATION

class Node:

    def __init__(self, student_id, name):
        self.student_id = student_id
        self.name = name
        self.left = None
        self.right = None


class BinarySearchTree:

    def __init__(self):
        self.root = None

    def insert(self, student_id, name):

        if self.root is None:
            self.root = Node(student_id, name)
        else:
            self._insert(self.root, student_id, name)

    def _insert(self, root, student_id, name):

        if student_id < root.student_id:

            if root.left is None:
                root.left = Node(student_id, name)
            else:
                self._insert(root.left, student_id, name)

        elif student_id > root.student_id:

            if root.right is None:
                root.right = Node(student_id, name)
            else:
                self._insert(root.right, student_id, name)

    def search(self, student_id):

        return self._search(self.root, student_id)

    def _search(self, root, student_id):

        if root is None:
            return None

        if root.student_id == student_id:
            return root

        elif student_id < root.student_id:
            return self._search(root.left, student_id)

        else:
            return self._search(root.right, student_id)



def bst_operations():

    st.subheader("🔍 Student Directory Search")

    st.write(
        "Search for students using their unique Student ID. "
        "The system uses a Binary Search Tree for searching."
    )

    if "campus_bst" not in st.session_state:
        st.session_state.campus_bst = BinarySearchTree()

    bst = st.session_state.campus_bst

    

    # Load students from database
    if not st.session_state.get("bst_loaded", False):

        from database import connect_db

        conn = connect_db()

        students = conn.execute(
            "SELECT student_id, name FROM students ORDER BY student_id"
        ).fetchall()

        conn.close()

        for student_id, name in students:
            bst.insert(student_id, name)

        st.session_state.bst_loaded = True

    st.write("### Search Student")

    student_id = st.number_input(
        "Enter Student ID",
        min_value=1,
        step=1,
        key="bst_student_id"
    )

    if st.button("Search Student"):

        result = bst.search(int(student_id))

        if result:
            st.success("Student Found!")

            col1, col2 = st.columns(2)

            col1.metric("Student ID", result.student_id)
            col2.write("**Student Name**")
            col2.write(result.name)

        else:
            st.error("Student not found!")


