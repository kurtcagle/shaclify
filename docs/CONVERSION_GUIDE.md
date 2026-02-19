# HR Database to RDF Conversion Guide

## Overview

This guide explains how to convert your HR SQL Server database to RDF using TARQL and the provided SHACL schema.

## Directory Structure

```
hr-conversion/
├── tarql/                          # TARQL query files
│   ├── 01_departments.tarql
│   ├── 02_positions.tarql
│   ├── 03_employees.tarql
│   ├── 04_employeepositions.tarql
│   ├── 05_salaries.tarql
│   ├── 06_benefits.tarql
│   ├── 07_employeebenefits.tarql
│   ├── 08_timeoffrequests.tarql
│   ├── 09_performancereviews.tarql
│   ├── 10_trainingcourses.tarql
│   └── 11_employeetraining.tarql
├── csv/                            # CSV input files
│   ├── departments.csv
│   ├── positions.csv
│   ├── employees.csv
│   └── ... (all table CSVs)
├── output/                         # Generated RDF files
│   ├── 01_departments.ttl
│   ├── 02_positions.ttl
│   └── ...
├── hr_database_shacl.ttl          # SHACL schema
├── convert_all.sh                 # Master conversion script
└── README.md                      # This file
```

## Prerequisites

### 1. Install TARQL

**Option A: Download Binary (Recommended)**
```bash
# Download from GitHub releases
wget https://github.com/tarql/tarql/releases/download/v1.2/tarql-1.2.tar.gz
tar -xzf tarql-1.2.tar.gz
cd tarql-1.2/bin
chmod +x tarql
# Add to PATH or use full path
```

**Option B: Build from Source**
```bash
git clone https://github.com/tarql/tarql.git
cd tarql
mvn package
# Binary will be in target/appassembler/bin/tarql
```

### 2. Install Python SHACL Validator (Optional)
```bash
pip install pyshacl
```

### 3. Install Apache Jena (Alternative Validator)
```bash
# Download from https://jena.apache.org/download/
wget https://dlcdn.apache.org/jena/binaries/apache-jena-4.10.0.tar.gz
tar -xzf apache-jena-4.10.0.tar.gz
```

## Step 1: Export Data from SQL Server

### Method A: Export to CSV Files

Run the following SQL scripts to export each table:

```sql
-- Export Departments
USE HumanResources;
GO

-- Enable xp_cmdshell (if not already enabled)
EXEC sp_configure 'show advanced options', 1;
RECONFIGURE;
EXEC sp_configure 'xp_cmdshell', 1;
RECONFIGURE;
GO

-- Export each table
EXEC xp_cmdshell 'bcp "SELECT * FROM HumanResources.dbo.Departments" queryout "C:\export\departments.csv" -c -t"," -T -S localhost';
EXEC xp_cmdshell 'bcp "SELECT * FROM HumanResources.dbo.Positions" queryout "C:\export\positions.csv" -c -t"," -T -S localhost';
EXEC xp_cmdshell 'bcp "SELECT * FROM HumanResources.dbo.Employees" queryout "C:\export\employees.csv" -c -t"," -T -S localhost';
EXEC xp_cmdshell 'bcp "SELECT * FROM HumanResources.dbo.EmployeePositions" queryout "C:\export\employeepositions.csv" -c -t"," -T -S localhost';
EXEC xp_cmdshell 'bcp "SELECT * FROM HumanResources.dbo.Salaries" queryout "C:\export\salaries.csv" -c -t"," -T -S localhost';
EXEC xp_cmdshell 'bcp "SELECT * FROM HumanResources.dbo.Benefits" queryout "C:\export\benefits.csv" -c -t"," -T -S localhost';
EXEC xp_cmdshell 'bcp "SELECT * FROM HumanResources.dbo.EmployeeBenefits" queryout "C:\export\employeebenefits.csv" -c -t"," -T -S localhost';
EXEC xp_cmdshell 'bcp "SELECT * FROM HumanResources.dbo.TimeOffRequests" queryout "C:\export\timeoffrequests.csv" -c -t"," -T -S localhost';
EXEC xp_cmdshell 'bcp "SELECT * FROM HumanResources.dbo.PerformanceReviews" queryout "C:\export\performancereviews.csv" -c -t"," -T -S localhost';
EXEC xp_cmdshell 'bcp "SELECT * FROM HumanResources.dbo.TrainingCourses" queryout "C:\export\trainingcourses.csv" -c -t"," -T -S localhost';
EXEC xp_cmdshell 'bcp "SELECT * FROM HumanResources.dbo.EmployeeTraining" queryout "C:\export\employeetraining.csv" -c -t"," -T -S localhost';
```

**Alternative: Using SQL Server Management Studio (SSMS)**

1. Right-click on database → Tasks → Export Data
2. Choose "Flat File Destination"
3. Select comma delimiter
4. Include column names in first row
5. Export each table separately

### Method B: Export to Excel with Multiple Sheets

**Using PowerShell Script:**

```powershell
# Export SQL Server tables to Excel with multiple sheets
$ServerInstance = "localhost"
$Database = "HumanResources"
$OutputFile = "C:\export\HR_Database.xlsx"

# Install ImportExcel module if not already installed
Install-Module -Name ImportExcel -Scope CurrentUser

# Get data and export to Excel
$tables = @(
    "Departments",
    "Positions", 
    "Employees",
    "EmployeePositions",
    "Salaries",
    "Benefits",
    "EmployeeBenefits",
    "TimeOffRequests",
    "PerformanceReviews",
    "TrainingCourses",
    "EmployeeTraining"
)

foreach ($table in $tables) {
    $query = "SELECT * FROM $table"
    $data = Invoke-Sqlcmd -ServerInstance $ServerInstance -Database $Database -Query $query
    $data | Export-Excel -Path $OutputFile -WorksheetName $table -AutoSize -TableName $table
}

Write-Host "Export complete: $OutputFile"
```

**Then convert Excel to CSV:**

```powershell
# Convert Excel sheets to CSV files
$excelFile = "C:\export\HR_Database.xlsx"
$outputDir = "C:\export\csv"

# Create output directory
New-Item -ItemType Directory -Force -Path $outputDir

# Open Excel
$excel = New-Object -ComObject Excel.Application
$excel.Visible = $false
$workbook = $excel.Workbooks.Open($excelFile)

# Export each worksheet
foreach ($worksheet in $workbook.Worksheets) {
    $csvFile = Join-Path $outputDir "$($worksheet.Name.ToLower()).csv"
    $worksheet.SaveAs($csvFile, 6)  # 6 = CSV format
    Write-Host "Exported: $csvFile"
}

# Close Excel
$workbook.Close($false)
$excel.Quit()
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($excel) | Out-Null
```

**Manual Method:**

1. Open Excel file
2. For each sheet:
   - Click on the sheet tab
   - File → Save As
   - Choose "CSV (Comma delimited) (*.csv)"
   - Save with lowercase name: `departments.csv`, `employees.csv`, etc.

## Step 2: Prepare CSV Files

### CSV Format Requirements

1. **Headers**: First row must contain column names matching SQL column names
2. **Delimiter**: Comma (`,`)
3. **Encoding**: UTF-8
4. **Line endings**: Unix (LF) or Windows (CRLF) both work
5. **Empty values**: Leave blank or use explicit NULL representation
6. **Boolean values**: Use `1`/`0` or `true`/`false`
7. **Dates**: ISO format preferred: `YYYY-MM-DD` or `YYYY-MM-DD HH:MM:SS`

### Example CSV File (departments.csv):

```csv
DepartmentID,DepartmentName,DepartmentCode,ManagerEmployeeID,Budget,CreatedDate,ModifiedDate
1,Information Technology,IT,1001,500000.00,2024-01-01 09:00:00,2024-01-01 09:00:00
2,Human Resources,HR,1002,250000.00,2024-01-01 09:00:00,2024-01-01 09:00:00
3,Finance,FIN,,350000.00,2024-01-01 09:00:00,2024-01-01 09:00:00
4,Sales,SALES,1004,600000.00,2024-01-01 09:00:00,2024-01-01 09:00:00
```

### Verify CSV Files

```bash
# Check CSV structure
head -5 csv/departments.csv
head -5 csv/employees.csv

# Count records
wc -l csv/*.csv
```

## Step 3: Run TARQL Conversion

### Method A: Using the Master Script (Recommended)

```bash
# Make script executable
chmod +x convert_all.sh

# Run conversion
./convert_all.sh
```

The script will:
1. Convert each CSV file to RDF/Turtle
2. Show progress and statistics
3. Combine all RDF files into one master file
4. Optionally validate against SHACL schema

### Method B: Convert Individual Tables

```bash
# Convert a single table
tarql tarql/03_employees.tarql csv/employees.csv > output/employees.ttl

# Convert multiple tables manually
for file in tarql/*.tarql; do
    table=$(basename "$file" .tarql)
    csv_file="csv/${table#*_}.csv"
    output_file="output/${table}.ttl"
    
    if [ -f "$csv_file" ]; then
        echo "Converting $csv_file..."
        tarql "$file" "$csv_file" > "$output_file"
    fi
done

# Combine all files
cat output/*.ttl > output/hr_database_complete.ttl
```

### Expected Output

```
========================================
HR Database CSV to RDF Conversion
========================================

Converting: departments.csv
  ✓ Success: Generated 28 triples
    Output: ./output/01_departments.ttl

Converting: positions.csv
  ✓ Success: Generated 45 triples
    Output: ./output/02_positions.ttl

...

Combining all RDF files...
✓ Combined RDF file created
  Output: ./output/hr_database_complete.ttl
  Total triples: 2,547
  File size: 458K

========================================
Conversion Summary
========================================
Total tables: 11
Successful: 11
Failed: 0

Conversion complete!
```

## Step 4: Validate RDF Output

### Method A: Using PySHACL

```bash
# Validate the complete RDF file
pyshacl -s hr_database_shacl.ttl \
        -d output/hr_database_complete.ttl \
        -f human

# Validate with detailed output
pyshacl -s hr_database_shacl.ttl \
        -d output/hr_database_complete.ttl \
        -f human \
        -o validation_report.txt
```

### Method B: Using Apache Jena

```bash
# Validate using Jena shacl command
shacl validate \
      --shapes=hr_database_shacl.ttl \
      --data=output/hr_database_complete.ttl
```

### Expected Validation Output

```
Validation Report
Conforms: True

Validation completed successfully!
All 2,547 triples conform to the SHACL schema.
```

## Step 5: Load into Triple Store

### Option A: Apache Jena Fuseki

```bash
# Start Fuseki server
cd apache-jena-fuseki-4.10.0
./fuseki-server --mem /hr

# Load data (in another terminal)
curl -X POST \
     -H "Content-Type: text/turtle" \
     --data-binary @output/hr_database_complete.ttl \
     http://localhost:3030/hr/data
```

### Option B: GraphDB

```bash
# Start GraphDB
cd graphdb-free-10.0.0/bin
./graphdb

# Create repository "hr" via web interface at http://localhost:7200
# Then load data via SPARQL Update:

# Load ontology
LOAD <file:///path/to/hr_database_shacl.ttl> INTO GRAPH <http://example.org/hr/schema>

# Load data
LOAD <file:///path/to/output/hr_database_complete.ttl> INTO GRAPH <http://example.org/hr/data>
```

### Option C: Stardog

```bash
# Create database
stardog-admin db create -n hr

# Load schema
stardog data add hr hr_database_shacl.ttl --named-graph http://example.org/hr/schema

# Load data
stardog data add hr output/hr_database_complete.ttl --named-graph http://example.org/hr/data
```

## Step 6: Query the Data

### Example SPARQL Queries

**Query 1: Get all employees with their current positions**

```sparql
PREFIX hr: <http://example.org/hr/ontology#>

SELECT ?empId ?firstName ?lastName ?posTitle ?deptName
WHERE {
  ?emp a hr:Employee ;
       hr:employeeId ?empId ;
       hr:firstName ?firstName ;
       hr:lastName ?lastName .
  
  ?empPos a hr:EmployeePosition ;
          hr:employee ?emp ;
          hr:isCurrent true ;
          hr:position ?pos ;
          hr:department ?dept .
  
  ?pos hr:positionTitle ?posTitle .
  ?dept hr:departmentName ?deptName .
}
ORDER BY ?lastName ?firstName
```

**Query 2: Find employees with salary above $100,000**

```sparql
PREFIX hr: <http://example.org/hr/ontology#>

SELECT ?empId ?firstName ?lastName ?salary
WHERE {
  ?emp a hr:Employee ;
       hr:employeeId ?empId ;
       hr:firstName ?firstName ;
       hr:lastName ?lastName .
  
  ?sal a hr:Salary ;
       hr:employee ?emp ;
       hr:salaryAmount ?salary ;
       hr:effectiveDate ?effDate .
  
  FILTER(?salary > 100000)
  FILTER(?effDate <= NOW())
  FILTER NOT EXISTS {
    ?sal hr:endDate ?endDate .
    FILTER(?endDate < NOW())
  }
}
ORDER BY DESC(?salary)
```

**Query 3: Get department employee counts**

```sparql
PREFIX hr: <http://example.org/hr/ontology#>

SELECT ?deptName (COUNT(?emp) AS ?employeeCount)
WHERE {
  ?dept a hr:Department ;
        hr:departmentName ?deptName .
  
  ?empPos a hr:EmployeePosition ;
          hr:department ?dept ;
          hr:isCurrent true ;
          hr:employee ?emp .
  
  ?emp hr:employeeStatus "Active" .
}
GROUP BY ?deptName
ORDER BY DESC(?employeeCount)
```

## Troubleshooting

### Common Issues

**Issue 1: TARQL not found**
```bash
# Check if tarql is in PATH
which tarql

# If not, use full path
/path/to/tarql-1.2/bin/tarql tarql/01_departments.tarql csv/departments.csv
```

**Issue 2: CSV encoding problems**
```bash
# Convert to UTF-8
iconv -f ISO-8859-1 -t UTF-8 input.csv > output.csv

# Or using dos2unix for line endings
dos2unix csv/*.csv
```

**Issue 3: Date format issues**
```bash
# Check date formats in CSV
grep -E "[0-9]{4}-[0-9]{2}-[0-9]{2}" csv/employees.csv | head -5

# Dates should be in ISO format: 2024-01-15 or 2024-01-15 09:30:00
```

**Issue 4: Empty/NULL values**
```bash
# TARQL handles empty values with BOUND() checks
# If you see errors, check for:
# - Completely empty cells (should be blank, not "NULL" string)
# - Incorrect delimiters
# - Quotes in unexpected places
```

**Issue 5: Validation failures**
```bash
# Get detailed validation report
pyshacl -s hr_database_shacl.ttl \
        -d output/hr_database_complete.ttl \
        -f human \
        --debug

# Check for:
# - Missing required properties (sh:minCount violations)
# - Invalid data types (sh:datatype violations)
# - Pattern mismatches (sh:pattern violations)
# - Foreign key references to non-existent entities
```

## Performance Tips

1. **Large datasets**: Process tables in parallel
   ```bash
   # Run conversions in parallel (GNU parallel required)
   ls tarql/*.tarql | parallel -j 4 'tarql {} csv/$(basename {} .tarql | cut -d_ -f2-).csv > output/$(basename {}).ttl'
   ```

2. **Memory optimization**: Process tables separately and load incrementally

3. **Validation optimization**: Validate individual tables first, then combined output

## Next Steps

1. **Explore the data**: Run SPARQL queries against your triple store
2. **Create visualizations**: Use tools like GraphDB's Visual Graph
3. **Integrate with other systems**: Connect via SPARQL endpoint
4. **Set up inference**: Enable RDFS/OWL reasoning for additional insights
5. **Create additional SHACL rules**: Add business logic and validation rules

## Additional Resources

- **TARQL Documentation**: https://github.com/tarql/tarql
- **SHACL Specification**: https://www.w3.org/TR/shacl/
- **SPARQL Tutorial**: https://www.w3.org/TR/sparql11-query/
- **PySHACL**: https://github.com/RDFLib/pySHACL
- **Apache Jena**: https://jena.apache.org/
- **GraphDB**: https://graphdb.ontotext.com/

## Support

For issues with:
- **TARQL queries**: Check the TARQL scripts in `tarql/` directory
- **SHACL schema**: Review `hr_database_shacl.ttl`
- **CSV format**: See examples in this guide
- **Conversion script**: Check `convert_all.sh`
