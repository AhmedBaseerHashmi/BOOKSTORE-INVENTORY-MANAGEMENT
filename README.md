# 📚 Bookstore Inventory Management System

## 1. Introduction

The **Bookstore Inventory Management System** is a database-driven application developed using Python, Tkinter, and MySQL. It is designed to manage bookstore inventory and organize book-related information in a structured way.
Main/ Book Inventory
<img width="1917" height="992" alt="authors" src="https://github.com/user-attachments/assets/a5804d17-808a-4ae3-82bd-b2260553ed03" />
                                                  
             Authors Management                                       
<img width="1917" height="992" alt="authors" src="https://github.com/user-attachments/assets/aa71c559-fd8e-46ec-afe9-f0442d9d0e2b" />
                                                
      Categories Management                                               
<img width="1911" height="997" alt="categories" src="https://github.com/user-attachments/assets/cab7d2bd-82b2-4eb8-b2c1-2f71807786b2" />
                                                
                          Publisher Management
                            
<img width="1917" height="1022" alt="publishers" src="https://github.com/user-attachments/assets/a08ce014-2a44-4c79-b4ea-05b7624d20f9" />
                                      Supplier Management          
<img width="1917" height="993" alt="image" src="https://github.com/user-attachments/assets/41fa9fec-04d3-44fc-a6c9-9612e40566ca" />
                                                  


## 2. Project Objectives

- To manage bookstore inventory efficiently.
- To store and organize book information.
- To maintain records of authors, categories, publishers, and suppliers.
- To make searching for books easier.
- To understand the practical implementation of database management using MySQL and Python.

## 3. Main Features

- **Book Management:** Organizes and displays book records.
- **Author Management:** Maintains information about book authors.
- **Category Management:** Organizes books according to their categories.
- **Publisher Management:** Stores publisher-related information.
- **Supplier Management:** Maintains supplier records.
- **Book Search:** Allows users to search using:
  - Book ID
  - Book Name
  - Author Name
  - ISBN
  - Category
- **Graphical User Interface:** Provides an easy-to-use interface developed with Tkinter.
- **Database Connectivity:** Connects the Python application with a MySQL database.

## 4. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Application development |
| Tkinter | Graphical User Interface |
| MySQL | Database management |
| MySQL Connector | Connecting Python with MySQL |

## 5. Database Structure

The system uses related database tables to organize bookstore information.

Main tables include:

- **Books:** Stores book details.
- **Authors:** Stores author information.
- **Categories:** Stores book categories.
- **Publishers:** Stores publisher information.
- **Suppliers:** Stores supplier information.

These tables are connected through relationships to organize the data and retrieve related information.

## 6. Application Interface

The application provides a graphical interface through which users can interact with the bookstore database.

Screenshots of the application can be added here to demonstrate its functionality.

## 7. Installation and Setup

Follow these steps to run the project:

1. Install Python on your computer.
2. Install MySQL Server and MySQL Workbench.
3. Install the MySQL Connector package:

   ```bash
   pip install mysql-connector-python
   ```

4. Create the required MySQL database named `bookstore`.
5. Create and configure the required database tables.
6. Open the Python source code.
7. Update the database connection settings (`DB_CONFIG`) according to your MySQL configuration.
8. Run the Python application.

## 8. Project Structure

BOOKSTORE-INVENTORY-MANAGEMENT/
│
├── bookstore_frontend (2).py
├── README.md
│
├── Main.png
├── Authors.png
├── Category.png
├── Publisher.png
└── Suppliers.png

## 9. Future Improvements

- Add book sales and billing functionality.
- Add stock quantity alerts.
- Generate inventory reports.
- Add user authentication.
- Improve the graphical interface.
- Add backup and recovery functionality.

## 10. Learning Outcomes

Through this project, we gained practical experience in:

- Python programming.
- GUI development using Tkinter.
- Database creation and management using MySQL.
- SQL queries and database relationships.
- Connecting Python applications with databases.
- Searching and retrieving records from multiple related tables.

## 11. Conclusion

The Bookstore Inventory Management System demonstrates how Python and MySQL can work together to develop a practical inventory management application. It provides an organized way to manage book-related records and makes searching and accessing inventory information easier.

---

**Developed By:**  
Ahmed Baseer Hashmi and
Shahzeb Amjad

**Project Type:** Database Management System  
**Language:** Python  
**Database:** MySQL  
**Interface:** Tkinter
