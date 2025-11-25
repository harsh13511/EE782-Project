: Fast Na+ channel

NEURON {
	SUFFIX nat
	USEION na READ ena WRITE ina
	RANGE gnafbar, ina, gna
}

UNITS {
	(mA) = (milliamp)
	(mV) = (millivolt)
	
}

INDEPENDENT {t FROM 0 TO 1 WITH 1 (ms)}

PARAMETER {
	v (mV)
	dt (ms)
	gnafbar= 1 (mho/cm2) <0,1e9>
	ena = 50 (mV)

}
STATE {
	m h
}
ASSIGNED {
	ina (mA/cm2)
	minf 
	hinf 
	mtau (ms)
	htau (ms)
	gna (mho/cm2)
	
}

INITIAL {
	rate(v)
	m = minf
	h = hinf
}

BREAKPOINT {
	SOLVE states METHOD cnexp
	gna = gnafbar*m*m*m*h
	ina = gna*(v-ena)
	
}

DERIVATIVE states {
	rate(v)
	m' = (minf-m)/mtau
	h' = (hinf-h)/htau
}

UNITSOFF

FUNCTION vtrap(x, y) { : Traps for 0 in denominator of rate equations
	UNITSOFF
	if (fabs(x / y) < 1e-6) {
		vtrap = y * (1 - x / y / 2)
	} else {
		vtrap = x / (exp(x / y) - 1)
	}
	UNITSON
}

FUNCTION malf(v){ LOCAL va 
	va=v+38
	malf = -0.182 * vtrap(va,-6)
}


FUNCTION mbet(v(mV))(/ms) { LOCAL vb 
	vb=v+38
	mbet = 0.124 * vtrap(vb,6)
}	


FUNCTION half(v(mV))(/ms) { LOCAL vc 
	vc=v+66
	half = 0.015 * vtrap(vc,6)
}


FUNCTION hbet(v(mV))(/ms) { LOCAL vd
	vd=v+66
	hbet = -0.015 * vtrap(vd,-6) 
}


PROCEDURE rate(v (mV)) {LOCAL q10, msum, hsum, ma, mb, ha, hb
	
	q10 = 2.3^((34-21)/10)
	ma=malf(v) 
	mb=mbet(v) 
	ha=half(v) 
	hb=hbet(v)
	
	msum = ma+mb
	minf = ma/msum
	mtau = 1/(q10*msum)
	
	hsum=ha+hb
	hinf=ha/hsum
	htau = 1 / (q10*hsum)
	
}
	
UNITSON




