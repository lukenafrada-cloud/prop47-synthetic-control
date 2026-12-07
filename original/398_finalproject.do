// Econ 398 Final Project: by Luke Nafrada, Jacob DeGraw, Dean Sheppard //
// Start date: 3/28/2024 //
// Last edit: 4/05/2024 //

cd "C:\Users\lnafrada\Box\398\Final project"
cap log close 
log using 398_final.log, replace 
clear



// Importing our macro-economic control variables by state and year //
import delimited macro-variables-by-state-v4.csv, clear 
sort statenum year 
save macro-variables-by-state2.dta, replace  
 

// Importing and cleaning data about business closures by sector, state, and year //
import delimited firm-data-by-state-year.csv, clear 


// Keeping only businesses classified as 'Reatail Trade' //
keep if sector == "44-45"

destring denom emp estabs estabs_entry estabs_entry_rate estabs_exit estabs_exit_rate firmdeath_emp firmdeath_estabs firmdeath_firms firms job_creation job_creation_births job_creation_continuers job_creation_rate job_creation_rate_births job_destruction job_destruction_continuers job_destruction_deaths job_destruction_rate job_destruction_rate_deaths net_job_creation net_job_creation_rate reallocation_rate, replace 

rename st statenum 

sort statenum year 



// Merging our two data sets // 
merge 1:1 statenum year using macro-variables-by-state2.dta
keep if _merge == 3
sort statenum year  

// Generating some control variables // 
gen jobloss_per1k = (job_destruction / pop) * 1000 
gen gdppc = (gdp / pop)   
gen estabs_pop = estabs_exit/pop 
by statenum: gen L_pop = pop[_n-1] if _n > 1 
gen pop_change = pop - L_pop 
drop L_pop 
gen small_age15_29 = age15_29/1000 
gen perecnt_age15_29 = small_age15_29/pop 
drop if year >= 2020  

// Keeping only the states that didn't raise the threshold in our observation window // 
keep if statenum == 16 | statenum == 48 | statenum == 55 | statenum == 19 | statenum == 26 | statenum == 12 | statenum == 23 | statenum == 25 | statenum == 36 | statenum == 34 | statenum == 42 | statenum == 54 | statenum == 51 | statenum == 37 | statenum == 6 

save master_data.dta, replace

// making a synthetic california // 
ssc install synth, replace all 
use master_data
tsset statenum year 



// Creating our synthetic with establishment exit rate // 
synth estabs_exit_rate gdppc perecnt_age15_29 pce pop_change unemp estabs_exit_rate(2013) estabs_exit_rate(2006) estabs_exit_rate(2000), trunit(6) trperiod(2014) xperiod(2000(1)2013) nested fig 




// Running a synthetic for all of the states //
levelsof statenum, local (statelist) 
global states `statelist'
foreach i of local statelist {
	synth estabs_exit_rate gdppc perecnt_age15_29 pce pop_change unemp estabs_exit_rate(2013) estabs_exit_rate(2006) estabs_exit_rate(2000), trunit(`i') trperiod(2014) xperiod(2000(1)2013) keep(synth_estabs_exit_rate_`i'.dta) replace 
}




// Running our placebo // 
foreach i of local statelist {
	use synth_estabs_exit_rate_`i'
	rename _time years
	gen treat`i' = _Y_treated - _Y_synthetic
	keep years treat`i'
	drop if missing(years)
	save synth_estabs_exit_rate_`i', replace
}

use synth_estabs_exit_rate_6, clear
foreach i of local statelist {
		qui merge 1:1 years using synth_estabs_exit_rate_`i', nogenerate
}

// Creating our Placebo Graph // 
foreach i of local statelist {
		local lp `lp' line treat`i' years, lcolor(gs12) ||
}
twoway `lp' || line treat6 years, lcolor(blue) legend(off) xline(2014, lpattern(dash)) yline(0, lpattern(dash)) 

log close




