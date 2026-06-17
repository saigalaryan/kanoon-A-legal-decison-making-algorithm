KANOON never ships generated NCRB statistics.

Download official Crime in India data from:
https://ncrb.gov.in/crime-in-india-year-wise.html

Place the CSV/XLSX files in this folder. The loader expects real columns:
year,state,city,crime_type,ipc_section,cases_registered,cases_chargesheeted,
cases_convicted,victims_male,victims_female,victims_children

If files are absent or columns are incomplete, the API raises DataNotFoundError.
