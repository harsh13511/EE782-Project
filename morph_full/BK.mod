TITLE BK-type Purkinje calcium-activated potassium current

COMMENT

NEURON implementation of a BK-channel in Purkinje cells
Kinetical Scheme: Hodgkin-Huxley (m^3*z^2*h)

Modified from Khaliq et al., J.Neurosci. 23(2003)4899
 
Laboratory for Neuronal Circuit Dynamics
RIKEN Brain Science Institute, Wako City, Japan
http://www.neurodynamics.brain.riken.jp

Reference: Akemann and Knoepfel, J.Neurosci. 26 (2006) 4602
Date of Implementation: May 2005
Contact: akemann@brain.riken.jp


ENDCOMMENT

NEURON {
       SUFFIX bk
       USEION k READ ek WRITE ik
       USEION ca READ cai
       RANGE gbar, gk,  ik, minf, taum, hinf, tauh, zinf, tauz
}

UNITS {
	(mV) = (millivolt)
	(mA) = (milliamp)
	(nA) = (nanoamp)
	(pA) = (picoamp)
	(S)  = (siemens)
	(nS) = (nanosiemens)
	(pS) = (picosiemens)
	(um) = (micron)
	(molar) = (1/liter)
	(mM) = (millimolar)	
}

CONSTANT {
	q10 = 3
}

PARAMETER {
	v (mV)
	celsius (degC)

	gbar = 0.0142 (S/cm2)

	ek = - 85 (mV)
	cai (mM)

}

ASSIGNED {
	ik (mA/cm2)
	qt
    gk (S/cm2)   
	minf
	taum (ms)
	hinf
	tauh (ms)
	zinf
    tauz (ms)
}

STATE {
	m   FROM 0 TO 1
	z   FROM 0 TO 1
	h   FROM 0 TO 1
}

INITIAL {
	qt = q10^((34-22 (degC))/10 (degC))
	rates(v)
	m = minf
	z = zinf
	h = hinf
}

BREAKPOINT {
	SOLVE states METHOD cnexp
      gk = gbar * m^3 * z^2 * h      
	  ik = gk * (v - ek)
}

DERIVATIVE states {
	rates(v)
	m' = (minf-m)/taum
	z' = (zinf-z)/tauz
	h' = (hinf-h)/tauh
}

PROCEDURE rates( v (mV) ) {
	minf = 1 / ( 1+exp(-(v+29)/6.2) )
	taum = 1000.505 * ( exp(-(v + 86 )/ 10 )) / qt
	
	zinf = 1 /(1 + 0.001/cai)
    tauz = 1/qt

	hinf = 0.085 + (1-0.085) / ( 1+exp((v+32)/6) )
	tauh = (1001.9) * ( exp(-(v+49)) / 13 ) / qt
}

