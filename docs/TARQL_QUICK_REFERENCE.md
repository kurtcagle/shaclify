# TARQL Quick Reference for HR Database Conversion

## Basic Pattern

```sparql
PREFIX hr: <http://example.org/hr/ontology#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>

CONSTRUCT {
  ?iri a hr:ClassName ;
    hr:property ?value .
}
WHERE {
  BIND(URI(CONCAT("http://example.org/hr/tablename/", STR(?ID))) AS ?iri)
  BIND(xsd:datatype(?CSVColumn) AS ?value)
}
```

## Common Patterns

### 1. Generate IRI from Primary Key
```sparql
BIND(URI(CONCAT("http://example.org/hr/employee/", STR(?EmployeeID))) AS ?empIri)
```

### 2. Cast to XSD Datatype
```sparql
# Integer
BIND(xsd:integer(?EmployeeID) AS ?employeeId)

# String
BIND(xsd:string(?FirstName) AS ?firstName)

# Decimal
BIND(xsd:decimal(?SalaryAmount) AS ?salaryAmount)

# Date
BIND(xsd:date(?HireDate) AS ?hireDate)

# DateTime
BIND(xsd:dateTime(?CreatedDate) AS ?createdDate)

# Boolean
BIND(xsd:boolean(?IsActive) AS ?isActive)
```

### 3. Handle Optional Fields (NULL values)
```sparql
BIND(IF(BOUND(?MiddleName) && ?MiddleName != "", 
        xsd:string(?MiddleName), 
        ?UNDEF) AS ?middleName)
```

### 4. Handle Boolean Values (Multiple Formats)
```sparql
BIND(IF(?IsActive = "1" || ?IsActive = "true" || ?IsActive = "True" || ?IsActive = "TRUE", 
        xsd:boolean("true"), 
        xsd:boolean("false")) AS ?isActive)
```

### 5. Create Foreign Key Reference
```sparql
# Required FK
BIND(URI(CONCAT("http://example.org/hr/employee/", STR(?EmployeeID))) AS ?employeeIri)

# Optional FK
BIND(IF(BOUND(?ManagerEmployeeID) && ?ManagerEmployeeID != "", 
        URI(CONCAT("http://example.org/hr/employee/", STR(?ManagerEmployeeID))), 
        ?UNDEF) AS ?managerEmployeeIri)
```

## IRI Construction Patterns

### Tables
```
http://example.org/hr/department/{DepartmentID}
http://example.org/hr/position/{PositionID}
http://example.org/hr/employee/{EmployeeID}
http://example.org/hr/employeeposition/{EmployeePositionID}
http://example.org/hr/salary/{SalaryID}
http://example.org/hr/benefit/{BenefitID}
http://example.org/hr/employeebenefit/{EmployeeBenefitID}
http://example.org/hr/timeoffrequest/{TimeOffRequestID}
http://example.org/hr/performancereview/{ReviewID}
http://example.org/hr/trainingcourse/{CourseID}
http://example.org/hr/employeetraining/{EmployeeTrainingID}
```

## SQL to XSD Datatype Mapping

| SQL Server Type | XSD Datatype | TARQL Cast |
|----------------|--------------|------------|
| INT, IDENTITY | xsd:integer | `xsd:integer(?value)` |
| NVARCHAR(n) | xsd:string | `xsd:string(?value)` |
| DECIMAL(p,s) | xsd:decimal | `xsd:decimal(?value)` |
| DATE | xsd:date | `xsd:date(?value)` |
| DATETIME2 | xsd:dateTime | `xsd:dateTime(?value)` |
| BIT | xsd:boolean | `xsd:boolean(?value)` |

## CSV Format Notes

1. **First row**: Must be column headers matching SQL column names
2. **Delimiter**: Comma (,)
3. **Quoting**: Use quotes for values containing commas
4. **NULL values**: Leave empty or blank
5. **Boolean**: Use 1/0 or true/false
6. **Dates**: ISO format: YYYY-MM-DD or YYYY-MM-DD HH:MM:SS

## Example CSV Row

```csv
DepartmentID,DepartmentName,DepartmentCode,ManagerEmployeeID,Budget,CreatedDate,ModifiedDate
1,Information Technology,IT,1001,500000.00,2024-01-01 09:00:00,2024-01-01 09:00:00
```

## Example RDF Output

```turtle
<http://example.org/hr/department/1> a hr:Department ;
    hr:departmentId 1 ;
    hr:departmentName "Information Technology" ;
    hr:departmentCode "IT" ;
    hr:managerEmployee <http://example.org/hr/employee/1001> ;
    hr:budget 500000.00 ;
    hr:createdDate "2024-01-01T09:00:00"^^xsd:dateTime ;
    hr:modifiedDate "2024-01-01T09:00:00"^^xsd:dateTime .
```

## Testing Individual Queries

```bash
# Test with first 5 rows
head -6 csv/employees.csv | tarql tarql/03_employees.tarql

# Test with specific row
echo "EmployeeID,FirstName,LastName,Email,DateOfBirth,HireDate,EmployeeStatus,CreatedDate,ModifiedDate" > test.csv
echo "1001,John,Doe,jdoe@example.com,1985-05-15,2020-01-15,Active,2024-01-01 09:00:00,2024-01-01 09:00:00" >> test.csv
tarql tarql/03_employees.tarql test.csv
```

## Debugging Tips

### 1. Check CSV Structure
```bash
# View first few lines
head -5 csv/employees.csv

# Count columns
head -1 csv/employees.csv | tr ',' '\n' | wc -l

# Check for problematic characters
file csv/employees.csv
```

### 2. Validate Generated RDF
```bash
# Check syntax with rapper
rapper -i turtle output/01_departments.ttl

# Count triples
grep -c "^\s*hr:" output/01_departments.ttl
```

### 3. Test Foreign Key References
```bash
# Extract all employee IRIs
grep "hr:employee <" output/*.ttl | sort -u

# Check if referenced employees exist
grep "<http://example.org/hr/employee/" output/03_employees.ttl
```

## Common Issues and Solutions

### Issue: Empty output file
- Check CSV file has headers in first row
- Verify column names match TARQL query variables
- Check for encoding issues (use UTF-8)

### Issue: Invalid IRIs
- Ensure no spaces in ID values
- Check for special characters
- Verify ID columns are not empty

### Issue: Type casting errors
- Check date format (use ISO: YYYY-MM-DD)
- Verify numeric values don't have currency symbols
- Check boolean values are 1/0 or true/false

### Issue: Missing triples
- Check for NULL handling with BOUND() and IF()
- Verify optional fields use ?UNDEF pattern
- Check for empty strings vs. NULL

## Performance Optimization

```bash
# Process in parallel (requires GNU parallel)
ls tarql/*.tarql | parallel -j 4 \
  'basename={}; table=$(basename $basename .tarql | cut -d_ -f2-); \
   tarql {} csv/${table}.csv > output/$(basename $basename .tarql).ttl'

# Stream large files
tarql --ntriples tarql/03_employees.tarql csv/employees.csv | \
  riot --output=turtle > output/03_employees.ttl
```

## Validation Checklist

- [ ] All CSV files exported with correct column names
- [ ] CSV files use UTF-8 encoding
- [ ] Date fields in ISO format
- [ ] No empty ID fields (primary keys)
- [ ] Boolean values are 1/0 or true/false
- [ ] Foreign key values match existing primary keys
- [ ] TARQL generates valid Turtle syntax
- [ ] RDF passes SHACL validation
- [ ] Triple counts match expected ranges
