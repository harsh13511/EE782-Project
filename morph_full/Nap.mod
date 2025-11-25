: Persistent Na+ channel

NEURON {
	SUFFIX nap
	USEION na READ ena WRITE ina
	RANGE gnapbar, ina, gna
}

UNITS {
	(mA) = (milliamp)
	(mV) = (millivolt)
	
}

INDEPENDENT {t FROM 0 TO 1 WITH 1 (ms)}

PARAMETER {
	v (mV)
	dt (ms)
	gnapbar= 0.005 (mho/cm2) <0,1e9>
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
	gna = gnapbar*m*m*m*h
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
	vc=v+17
	half = 2.88e-6 * vtrap(vc,4.63)
}

FUNCTION hbet(v(mV))(/ms) { LOCAL vd
	vd=v+64.4
	hbet = -6.94e-6 * vtrap(vd,-2.63) 
}

FUNCTION mi(v(mV))(/ms) { LOCAL ve
	ve=v+52.6
	mi = 1 / (1+exp(-(ve)/4.6))
}	

FUNCTION hi(v(mV))(/ms) { LOCAL vf
	vf=v+48.8
	hi = 1 / (1+exp((vf)/10))
}

PROCEDURE rate(v (mV)) {LOCAL q10, msum, hsum, ma, mb, ha, hb
	
	q10 = 2.3^((34-21)/10)
	ma=malf(v) 
	mb=mbet(v) 
	ha=half(v) 
	hb=hbet(v)
	minf = mi(v)
	hinf = hi(v)
	
	msum = ma+mb
	hsum=ha+hb
	mtau = 6/(q10*msum)
	htau = 1 / (q10*hsum)
	
}
	
UNITSON