#!/usr/bin/env python3
"""
Complete HR Database TARQL Converter
Converts all 11 CSV tables to RDF using TARQL transformation logic
"""

import csv
from rdflib import Graph, Namespace, Literal, URIRef
from rdflib.namespace import RDF, XSD, RDFS
import os
from datetime import datetime

HR = Namespace("http://example.org/hr/ontology#")

class HRTarqlConverter:
    def __init__(self):
        self.graph = Graph()
        self.graph.bind("hr", HR)
        self.graph.bind("xsd", XSD)
        self.stats = {}
    
    def safe_uri(self, path, id_val):
        if not id_val or str(id_val).strip() in ('', 'NULL', 'null'):
            return None
        return URIRef(f"http://example.org/hr/{path}/{id_val}")
    
    def safe_literal(self, value, datatype=None):
        if value is None or str(value).strip() in ('', 'NULL', 'null'):
            return None
        try:
            value = str(value).strip()
            if datatype:
                if datatype == XSD.integer:
                    return Literal(int(float(value)), datatype=datatype)
                elif datatype == XSD.decimal:
                    return Literal(float(value), datatype=datatype)
                else:
                    return Literal(value, datatype=datatype)
            return Literal(value)
        except:
            return None
    
    def parse_boolean(self, value):
        if not value or str(value).strip() == '':
            return None
        return Literal(str(value).strip() in ('1', 'true', 'True', 'TRUE'), datatype=XSD.boolean)
    
    # Table 1: Departments
    def process_departments(self, csv_file):
        print(f"Converting departments.csv...")
        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            count = 0
            for row in reader:
                dept_uri = self.safe_uri("department", row.get('DepartmentID'))
                if not dept_uri:
                    continue
                
                self.graph.add((dept_uri, RDF.type, HR.Department))
                
                if lit := self.safe_literal(row.get('DepartmentID'), XSD.integer):
                    self.graph.add((dept_uri, HR.departmentId, lit))
                if lit := self.safe_literal(row.get('DepartmentName'), XSD.string):
                    self.graph.add((dept_uri, HR.departmentName, lit))
                if lit := self.safe_literal(row.get('DepartmentCode'), XSD.string):
                    self.graph.add((dept_uri, HR.departmentCode, lit))
                if lit := self.safe_literal(row.get('Budget'), XSD.decimal):
                    self.graph.add((dept_uri, HR.budget, lit))
                if lit := self.safe_literal(row.get('CreatedDate'), XSD.dateTime):
                    self.graph.add((dept_uri, HR.createdDate, lit))
                if lit := self.safe_literal(row.get('ModifiedDate'), XSD.dateTime):
                    self.graph.add((dept_uri, HR.modifiedDate, lit))
                
                if manager_uri := self.safe_uri("employee", row.get('ManagerEmployeeID')):
                    self.graph.add((dept_uri, HR.managerEmployee, manager_uri))
                
                count += 1
        self.stats['Departments'] = count
        print(f"  ✓ {count} departments")
        return count
    
    # Table 2: Positions
    def process_positions(self, csv_file):
        print(f"Converting positions.csv...")
        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            count = 0
            for row in reader:
                pos_uri = self.safe_uri("position", row.get('PositionID'))
                if not pos_uri:
                    continue
                
                self.graph.add((pos_uri, RDF.type, HR.Position))
                
                if lit := self.safe_literal(row.get('PositionID'), XSD.integer):
                    self.graph.add((pos_uri, HR.positionId, lit))
                if lit := self.safe_literal(row.get('PositionTitle'), XSD.string):
                    self.graph.add((pos_uri, HR.positionTitle, lit))
                if lit := self.safe_literal(row.get('PositionCode'), XSD.string):
                    self.graph.add((pos_uri, HR.positionCode, lit))
                if lit := self.safe_literal(row.get('JobLevel'), XSD.integer):
                    self.graph.add((pos_uri, HR.jobLevel, lit))
                if lit := self.safe_literal(row.get('MinSalary'), XSD.decimal):
                    self.graph.add((pos_uri, HR.minSalary, lit))
                if lit := self.safe_literal(row.get('MaxSalary'), XSD.decimal):
                    self.graph.add((pos_uri, HR.maxSalary, lit))
                if lit := self.safe_literal(row.get('Description'), XSD.string):
                    self.graph.add((pos_uri, HR.description, lit))
                if lit := self.safe_literal(row.get('CreatedDate'), XSD.dateTime):
                    self.graph.add((pos_uri, HR.createdDate, lit))
                
                count += 1
        self.stats['Positions'] = count
        print(f"  ✓ {count} positions")
        return count
    
    # Table 3: Employees
    def process_employees(self, csv_file):
        print(f"Converting employees.csv...")
        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            count = 0
            for row in reader:
                emp_uri = self.safe_uri("employee", row.get('EmployeeID'))
                if not emp_uri:
                    continue
                
                self.graph.add((emp_uri, RDF.type, HR.Employee))
                
                # Required fields
                if lit := self.safe_literal(row.get('EmployeeID'), XSD.integer):
                    self.graph.add((emp_uri, HR.employeeId, lit))
                if lit := self.safe_literal(row.get('FirstName'), XSD.string):
                    self.graph.add((emp_uri, HR.firstName, lit))
                if lit := self.safe_literal(row.get('LastName'), XSD.string):
                    self.graph.add((emp_uri, HR.lastName, lit))
                if lit := self.safe_literal(row.get('Email'), XSD.string):
                    self.graph.add((emp_uri, HR.email, lit))
                if lit := self.safe_literal(row.get('DateOfBirth'), XSD.date):
                    self.graph.add((emp_uri, HR.dateOfBirth, lit))
                if lit := self.safe_literal(row.get('HireDate'), XSD.date):
                    self.graph.add((emp_uri, HR.hireDate, lit))
                if lit := self.safe_literal(row.get('CreatedDate'), XSD.dateTime):
                    self.graph.add((emp_uri, HR.createdDate, lit))
                if lit := self.safe_literal(row.get('ModifiedDate'), XSD.dateTime):
                    self.graph.add((emp_uri, HR.modifiedDate, lit))
                
                # EmployeeStatus - plain literal for SHACL enumeration
                if val := row.get('EmployeeStatus'):
                    if val.strip():
                        self.graph.add((emp_uri, HR.employeeStatus, Literal(val.strip())))
                
                # Optional fields
                optional_string = ['MiddleName', 'Phone', 'SSN', 'Address', 'City', 'State', 
                                 'ZipCode', 'EmergencyContactName', 'EmergencyContactPhone']
                for field in optional_string:
                    if lit := self.safe_literal(row.get(field), XSD.string):
                        prop = HR[field[0].lower() + field[1:]]
                        self.graph.add((emp_uri, prop, lit))
                
                if lit := self.safe_literal(row.get('TerminationDate'), XSD.date):
                    self.graph.add((emp_uri, HR.terminationDate, lit))
                
                count += 1
        self.stats['Employees'] = count
        print(f"  ✓ {count} employees")
        return count
    
    # Table 4: EmployeePositions
    def process_employeepositions(self, csv_file):
        print(f"Converting employeepositions.csv...")
        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            count = 0
            for row in reader:
                ep_uri = self.safe_uri("employeeposition", row.get('EmployeePositionID'))
                if not ep_uri:
                    continue
                
                self.graph.add((ep_uri, RDF.type, HR.EmployeePosition))
                
                if lit := self.safe_literal(row.get('EmployeePositionID'), XSD.integer):
                    self.graph.add((ep_uri, HR.employeePositionId, lit))
                if lit := self.safe_literal(row.get('StartDate'), XSD.date):
                    self.graph.add((ep_uri, HR.startDate, lit))
                if lit := self.safe_literal(row.get('EndDate'), XSD.date):
                    self.graph.add((ep_uri, HR.endDate, lit))
                if lit := self.parse_boolean(row.get('IsCurrent')):
                    self.graph.add((ep_uri, HR.isCurrent, lit))
                if lit := self.safe_literal(row.get('ReasonForChange'), XSD.string):
                    self.graph.add((ep_uri, HR.reasonForChange, lit))
                if lit := self.safe_literal(row.get('CreatedDate'), XSD.dateTime):
                    self.graph.add((ep_uri, HR.createdDate, lit))
                
                # Foreign keys
                if uri := self.safe_uri("employee", row.get('EmployeeID')):
                    self.graph.add((ep_uri, HR.employee, uri))
                if uri := self.safe_uri("department", row.get('DepartmentID')):
                    self.graph.add((ep_uri, HR.department, uri))
                if uri := self.safe_uri("position", row.get('PositionID')):
                    self.graph.add((ep_uri, HR.position, uri))
                
                count += 1
        self.stats['EmployeePositions'] = count
        print(f"  ✓ {count} employee positions")
        return count
    
    # Table 5: Salaries
    def process_salaries(self, csv_file):
        print(f"Converting salaries.csv...")
        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            count = 0
            for row in reader:
                sal_uri = self.safe_uri("salary", row.get('SalaryID'))
                if not sal_uri:
                    continue
                
                self.graph.add((sal_uri, RDF.type, HR.Salary))
                
                if lit := self.safe_literal(row.get('SalaryID'), XSD.integer):
                    self.graph.add((sal_uri, HR.salaryId, lit))
                if lit := self.safe_literal(row.get('SalaryAmount'), XSD.decimal):
                    self.graph.add((sal_uri, HR.salaryAmount, lit))
                if lit := self.safe_literal(row.get('EffectiveDate'), XSD.date):
                    self.graph.add((sal_uri, HR.effectiveDate, lit))
                if lit := self.safe_literal(row.get('EndDate'), XSD.date):
                    self.graph.add((sal_uri, HR.endDate, lit))
                if lit := self.safe_literal(row.get('SalaryType'), XSD.string):
                    self.graph.add((sal_uri, HR.salaryType, lit))
                if lit := self.safe_literal(row.get('ChangeReason'), XSD.string):
                    self.graph.add((sal_uri, HR.changeReason, lit))
                if lit := self.safe_literal(row.get('CreatedDate'), XSD.dateTime):
                    self.graph.add((sal_uri, HR.createdDate, lit))
                
                # Foreign keys
                if uri := self.safe_uri("employee", row.get('EmployeeID')):
                    self.graph.add((sal_uri, HR.employee, uri))
                if uri := self.safe_uri("employee", row.get('ApprovedBy')):
                    self.graph.add((sal_uri, HR.approvedBy, uri))
                
                count += 1
        self.stats['Salaries'] = count
        print(f"  ✓ {count} salaries")
        return count
    
    # Table 6: Benefits
    def process_benefits(self, csv_file):
        print(f"Converting benefits.csv...")
        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            count = 0
            for row in reader:
                ben_uri = self.safe_uri("benefit", row.get('BenefitID'))
                if not ben_uri:
                    continue
                
                self.graph.add((ben_uri, RDF.type, HR.Benefit))
                
                if lit := self.safe_literal(row.get('BenefitID'), XSD.integer):
                    self.graph.add((ben_uri, HR.benefitId, lit))
                if lit := self.safe_literal(row.get('BenefitName'), XSD.string):
                    self.graph.add((ben_uri, HR.benefitName, lit))
                if lit := self.safe_literal(row.get('BenefitType'), XSD.string):
                    self.graph.add((ben_uri, HR.benefitType, lit))
                if lit := self.safe_literal(row.get('Description'), XSD.string):
                    self.graph.add((ben_uri, HR.description, lit))
                if lit := self.safe_literal(row.get('EmployerCost'), XSD.decimal):
                    self.graph.add((ben_uri, HR.employerCost, lit))
                if lit := self.safe_literal(row.get('EmployeeCost'), XSD.decimal):
                    self.graph.add((ben_uri, HR.employeeCost, lit))
                if lit := self.parse_boolean(row.get('IsActive')):
                    self.graph.add((ben_uri, HR.isActive, lit))
                if lit := self.safe_literal(row.get('CreatedDate'), XSD.dateTime):
                    self.graph.add((ben_uri, HR.createdDate, lit))
                
                count += 1
        self.stats['Benefits'] = count
        print(f"  ✓ {count} benefits")
        return count
    
    # Table 7: EmployeeBenefits
    def process_employeebenefits(self, csv_file):
        print(f"Converting employeebenefits.csv...")
        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            count = 0
            for row in reader:
                eb_uri = self.safe_uri("employeebenefit", row.get('EmployeeBenefitID'))
                if not eb_uri:
                    continue
                
                self.graph.add((eb_uri, RDF.type, HR.EmployeeBenefit))
                
                if lit := self.safe_literal(row.get('EmployeeBenefitID'), XSD.integer):
                    self.graph.add((eb_uri, HR.employeeBenefitId, lit))
                if lit := self.safe_literal(row.get('EnrollmentDate'), XSD.date):
                    self.graph.add((eb_uri, HR.enrollmentDate, lit))
                if lit := self.safe_literal(row.get('TerminationDate'), XSD.date):
                    self.graph.add((eb_uri, HR.terminationDate, lit))
                if lit := self.safe_literal(row.get('CoverageLevel'), XSD.string):
                    self.graph.add((eb_uri, HR.coverageLevel, lit))
                if lit := self.parse_boolean(row.get('IsActive')):
                    self.graph.add((eb_uri, HR.isActive, lit))
                if lit := self.safe_literal(row.get('CreatedDate'), XSD.dateTime):
                    self.graph.add((eb_uri, HR.createdDate, lit))
                
                # Foreign keys
                if uri := self.safe_uri("employee", row.get('EmployeeID')):
                    self.graph.add((eb_uri, HR.employee, uri))
                if uri := self.safe_uri("benefit", row.get('BenefitID')):
                    self.graph.add((eb_uri, HR.benefit, uri))
                
                count += 1
        self.stats['EmployeeBenefits'] = count
        print(f"  ✓ {count} employee benefits")
        return count
    
    # Table 8: TimeOffRequests
    def process_timeoffrequests(self, csv_file):
        print(f"Converting timeoffrequests.csv...")
        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            count = 0
            for row in reader:
                to_uri = self.safe_uri("timeoffrequest", row.get('TimeOffRequestID'))
                if not to_uri:
                    continue
                
                self.graph.add((to_uri, RDF.type, HR.TimeOffRequest))
                
                if lit := self.safe_literal(row.get('TimeOffRequestID'), XSD.integer):
                    self.graph.add((to_uri, HR.timeOffRequestId, lit))
                if lit := self.safe_literal(row.get('RequestType'), XSD.string):
                    self.graph.add((to_uri, HR.requestType, lit))
                if lit := self.safe_literal(row.get('StartDate'), XSD.date):
                    self.graph.add((to_uri, HR.startDate, lit))
                if lit := self.safe_literal(row.get('EndDate'), XSD.date):
                    self.graph.add((to_uri, HR.endDate, lit))
                if lit := self.safe_literal(row.get('TotalDays'), XSD.decimal):
                    self.graph.add((to_uri, HR.totalDays, lit))
                if lit := self.safe_literal(row.get('RequestStatus'), XSD.string):
                    self.graph.add((to_uri, HR.requestStatus, lit))
                if lit := self.safe_literal(row.get('RequestDate'), XSD.dateTime):
                    self.graph.add((to_uri, HR.requestDate, lit))
                if lit := self.safe_literal(row.get('ApprovalDate'), XSD.dateTime):
                    self.graph.add((to_uri, HR.approvalDate, lit))
                if lit := self.safe_literal(row.get('Comments'), XSD.string):
                    self.graph.add((to_uri, HR.comments, lit))
                
                # Foreign keys
                if uri := self.safe_uri("employee", row.get('EmployeeID')):
                    self.graph.add((to_uri, HR.employee, uri))
                if uri := self.safe_uri("employee", row.get('ApprovedBy')):
                    self.graph.add((to_uri, HR.approvedBy, uri))
                
                count += 1
        self.stats['TimeOffRequests'] = count
        print(f"  ✓ {count} time off requests")
        return count
    
    # Table 9: PerformanceReviews
    def process_performancereviews(self, csv_file):
        print(f"Converting performancereviews.csv...")
        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            count = 0
            for row in reader:
                pr_uri = self.safe_uri("performancereview", row.get('ReviewID'))
                if not pr_uri:
                    continue
                
                self.graph.add((pr_uri, RDF.type, HR.PerformanceReview))
                
                if lit := self.safe_literal(row.get('ReviewID'), XSD.integer):
                    self.graph.add((pr_uri, HR.reviewId, lit))
                if lit := self.safe_literal(row.get('ReviewDate'), XSD.date):
                    self.graph.add((pr_uri, HR.reviewDate, lit))
                if lit := self.safe_literal(row.get('ReviewPeriodStart'), XSD.date):
                    self.graph.add((pr_uri, HR.reviewPeriodStart, lit))
                if lit := self.safe_literal(row.get('ReviewPeriodEnd'), XSD.date):
                    self.graph.add((pr_uri, HR.reviewPeriodEnd, lit))
                if lit := self.safe_literal(row.get('OverallRating'), XSD.decimal):
                    self.graph.add((pr_uri, HR.overallRating, lit))
                if lit := self.safe_literal(row.get('StrengthsComments'), XSD.string):
                    self.graph.add((pr_uri, HR.strengthsComments, lit))
                if lit := self.safe_literal(row.get('ImprovementComments'), XSD.string):
                    self.graph.add((pr_uri, HR.improvementComments, lit))
                if lit := self.safe_literal(row.get('Goals'), XSD.string):
                    self.graph.add((pr_uri, HR.goals, lit))
                if lit := self.parse_boolean(row.get('EmployeeAcknowledged')):
                    self.graph.add((pr_uri, HR.employeeAcknowledged, lit))
                if lit := self.safe_literal(row.get('AcknowledgedDate'), XSD.dateTime):
                    self.graph.add((pr_uri, HR.acknowledgedDate, lit))
                if lit := self.safe_literal(row.get('CreatedDate'), XSD.dateTime):
                    self.graph.add((pr_uri, HR.createdDate, lit))
                
                # Foreign keys
                if uri := self.safe_uri("employee", row.get('EmployeeID')):
                    self.graph.add((pr_uri, HR.employee, uri))
                if uri := self.safe_uri("employee", row.get('ReviewerID')):
                    self.graph.add((pr_uri, HR.reviewer, uri))
                
                count += 1
        self.stats['PerformanceReviews'] = count
        print(f"  ✓ {count} performance reviews")
        return count
    
    # Table 10: TrainingCourses
    def process_trainingcourses(self, csv_file):
        print(f"Converting trainingcourses.csv...")
        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            count = 0
            for row in reader:
                tc_uri = self.safe_uri("trainingcourse", row.get('CourseID'))
                if not tc_uri:
                    continue
                
                self.graph.add((tc_uri, RDF.type, HR.TrainingCourse))
                
                if lit := self.safe_literal(row.get('CourseID'), XSD.integer):
                    self.graph.add((tc_uri, HR.courseId, lit))
                if lit := self.safe_literal(row.get('CourseName'), XSD.string):
                    self.graph.add((tc_uri, HR.courseName, lit))
                if lit := self.safe_literal(row.get('CourseCode'), XSD.string):
                    self.graph.add((tc_uri, HR.courseCode, lit))
                if lit := self.safe_literal(row.get('Provider'), XSD.string):
                    self.graph.add((tc_uri, HR.provider, lit))
                if lit := self.safe_literal(row.get('Description'), XSD.string):
                    self.graph.add((tc_uri, HR.description, lit))
                if lit := self.safe_literal(row.get('DurationHours'), XSD.decimal):
                    self.graph.add((tc_uri, HR.durationHours, lit))
                if lit := self.safe_literal(row.get('Cost'), XSD.decimal):
                    self.graph.add((tc_uri, HR.cost, lit))
                if lit := self.parse_boolean(row.get('IsActive')):
                    self.graph.add((tc_uri, HR.isActive, lit))
                if lit := self.safe_literal(row.get('CreatedDate'), XSD.dateTime):
                    self.graph.add((tc_uri, HR.createdDate, lit))
                
                count += 1
        self.stats['TrainingCourses'] = count
        print(f"  ✓ {count} training courses")
        return count
    
    # Table 11: EmployeeTraining
    def process_employeetraining(self, csv_file):
        print(f"Converting employeetraining.csv...")
        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            count = 0
            for row in reader:
                et_uri = self.safe_uri("employeetraining", row.get('EmployeeTrainingID'))
                if not et_uri:
                    continue
                
                self.graph.add((et_uri, RDF.type, HR.EmployeeTraining))
                
                if lit := self.safe_literal(row.get('EmployeeTrainingID'), XSD.integer):
                    self.graph.add((et_uri, HR.employeeTrainingId, lit))
                if lit := self.safe_literal(row.get('EnrollmentDate'), XSD.date):
                    self.graph.add((et_uri, HR.enrollmentDate, lit))
                if lit := self.safe_literal(row.get('CompletionDate'), XSD.date):
                    self.graph.add((et_uri, HR.completionDate, lit))
                if lit := self.safe_literal(row.get('Status'), XSD.string):
                    self.graph.add((et_uri, HR.status, lit))
                if lit := self.safe_literal(row.get('Score'), XSD.decimal):
                    self.graph.add((et_uri, HR.score, lit))
                if lit := self.safe_literal(row.get('CertificationNumber'), XSD.string):
                    self.graph.add((et_uri, HR.certificationNumber, lit))
                if lit := self.safe_literal(row.get('ExpirationDate'), XSD.date):
                    self.graph.add((et_uri, HR.expirationDate, lit))
                if lit := self.safe_literal(row.get('Comments'), XSD.string):
                    self.graph.add((et_uri, HR.comments, lit))
                if lit := self.safe_literal(row.get('CreatedDate'), XSD.dateTime):
                    self.graph.add((et_uri, HR.createdDate, lit))
                
                # Foreign keys
                if uri := self.safe_uri("employee", row.get('EmployeeID')):
                    self.graph.add((et_uri, HR.employee, uri))
                if uri := self.safe_uri("trainingcourse", row.get('CourseID')):
                    self.graph.add((et_uri, HR.course, uri))
                
                count += 1
        self.stats['EmployeeTraining'] = count
        print(f"  ✓ {count} employee training records")
        return count

def main():
    print("=" * 80)
    print("HR Database Complete TARQL Conversion")
    print("Converting all 11 CSV tables to RDF/Turtle")
    print("=" * 80)
    print()
    
    converter = HRTarqlConverter()
    
    upload_dir = "/mnt/user-data/uploads"
    output_dir = "/mnt/user-data/outputs"
    
    # Process all tables in order
    tables = [
        ('departments.csv', converter.process_departments),
        ('positions.csv', converter.process_positions),
        ('employees.csv', converter.process_employees),
        ('employeepositions.csv', converter.process_employeepositions),
        ('salaries.csv', converter.process_salaries),
        ('benefits.csv', converter.process_benefits),
        ('employeebenefits.csv', converter.process_employeebenefits),
        ('timeoffrequests.csv', converter.process_timeoffrequests),
        ('performancereviews.csv', converter.process_performancereviews),
        ('trainingcourses.csv', converter.process_trainingcourses),
        ('employeetraining.csv', converter.process_employeetraining),
    ]
    
    total_records = 0
    for filename, processor in tables:
        filepath = os.path.join(upload_dir, filename)
        if os.path.exists(filepath):
            total_records += processor(filepath)
        else:
            print(f"Warning: {filename} not found")
    
    # Save output
    output_file = os.path.join(output_dir, "hr_database_complete.ttl")
    print(f"\n{'='*80}")
    print(f"Saving to {output_file}...")
    converter.graph.serialize(destination=output_file, format='turtle')
    
    triple_count = len(converter.graph)
    file_size = os.path.getsize(output_file)
    
    print(f"  ✓ Generated {triple_count:,} triples")
    print(f"  ✓ File size: {file_size:,} bytes ({file_size/1024:.1f} KB)")
    
    # Summary
    print(f"\n{'='*80}")
    print("Conversion Summary")
    print("=" * 80)
    print(f"Total records converted: {total_records:,}")
    print(f"Total triples generated: {triple_count:,}")
    print(f"\nRecords by table:")
    for table, count in converter.stats.items():
        print(f"  {table:.<30} {count:>6,}")
    print(f"\n{'='*80}")
    print("✓ Conversion complete!")
    print("=" * 80)
    
    return output_file

if __name__ == "__main__":
    output_file = main()
