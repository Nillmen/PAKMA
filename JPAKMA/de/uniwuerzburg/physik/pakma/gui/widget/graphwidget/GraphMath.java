package de.uniwuerzburg.physik.pakma.gui.widget.graphwidget;

public class GraphMath {
    private final static double LN10 = Math.log( 10.0 );
    private static MantissaExponent tmp0 = new MantissaExponent();
    private static MantissaExponent tmp1 = new MantissaExponent();

    public static class MantissaExponent {
        public double mantissa;
        public double exponent;

        public MantissaExponent( double m, double e ) {
            mantissa = m;
            exponent = e;
        }

        public MantissaExponent() {
            this( 0.0, 0.0 );
        }

        public double getMantissa() {
            return mantissa;
        }

        public double getExponent() {
            return exponent;
        }
    }

    public static class MinMax {
        public double min;
        public double max;

        public MinMax( double min, double max ) {
            this.min = min;
            this.max = max;
        }

        public MinMax() {
            this( 0.0, 0.0 );
        }

        public double getMin() {
            return min;
        }

        public double getMax() {
            return max;
        }
    }

    public final static MantissaExponent splitMantissaExponent( double n, MantissaExponent result ) {
        if ( n==0.0 ) {
            result.mantissa = result.exponent = 0.0;
        } else {
            boolean neg;
            if ( n<0.0 ) {
                n = -n;
                neg = true;
            } else
                neg = false;
            result.exponent = Math.floor( Math.log( n ) / LN10 );
            double m = n / Math.pow( 10.0, result.exponent );
            result.mantissa = neg?-m:m;
        }

        return result;
    }

    public final static MantissaExponent splitMantissaExponent( double n ) {
        return splitMantissaExponent( n, new MantissaExponent() );
    }

    public final static double mantissa( double n ) {
        boolean neg;
        if ( n<0.0 ) {
            n = -n;
            neg = true;
        } else
            neg = false;

        n /= Math.pow( 10.0, Math.floor( Math.log( n ) / LN10 ) );
        return neg?-n:n;
    }

    public final static double exponent( double n ) {
        if ( n<0.0 )
            n = -n;
        return Math.floor( Math.log( n ) / LN10 );
    }

    /**
     * beginOfAxis erniedrigt die Mantisse des Eingabewerts so, dass hinter
     * dem Komma eine 0 oder eine 5 steht.
     *
     * Bsp.: 1.233 liefert 1.0, -176 liefert -200 (-176.0 = -1.76E2 mit
     * Mantisse -1.76)
     **/
    public final static double beginOfAxis( double d ) {
        return beginOfAxis( splitMantissaExponent( d, tmp0 ) );
    }

    public final static double beginOfAxis( MantissaExponent n ) {
        double result;

        if ( n.mantissa!=0.0 ) {
            if ( n.mantissa<0.0 ) {
                if ( (int)n.mantissa==(int)(n.mantissa-0.5) ) {
                    n.mantissa = (double)((int)n.mantissa)-0.5;
                } else {
                    n.mantissa = (double)((int)n.mantissa-1);
                }
            } else {
                if ( (int)n.mantissa==(int)(n.mantissa+0.5) ) {
                    n.mantissa = (double)((int)n.mantissa);
                } else {
                    n.mantissa = ((int)n.mantissa)+0.5;
                }
            }
            result = n.mantissa*Math.pow( 10.0, n.exponent );
        } else
            result = 0.0;

        return result;
    }

    /**
     * endOfAxis erh�ht die Mantisse des Eingabewerts so, dass hinter dem
     * Komma eine 0 oder eine 5 steht.
     *
     * Bsp.: 1.233 liefert 1.5, -176 liefert -150 (-176.0 = -1.76E2 mit
     * Mantisse -1.76)
     **/
    public final static double endOfAxis( double d ) {
        return endOfAxis( splitMantissaExponent( d, tmp0 ) );
    }

    public final static double endOfAxis( MantissaExponent n ) {
        double result;

        if ( n.mantissa!=0.0 ) {
            if ( n.mantissa<0.0 ) {
                if ( (int)n.mantissa==(int)(n.mantissa-0.5) ) {
                    n.mantissa = (double)((int)n.mantissa);
                } else {
                    n.mantissa = (double)((int)n.mantissa-0.5);
                }
            } else {
                if ( (int)n.mantissa==(int)(n.mantissa+0.5) ) {
                    n.mantissa = (double)((int)n.mantissa+0.5);
                } else {
                    n.mantissa = (double)((int)n.mantissa+1);
                }
            }
            result = n.mantissa*Math.pow( 10.0, n.exponent );
        } else
            result = 0.0;

        return result;
    }

    /**
     * Vergleicht zwei double-Zahlen. Haben sie unterschiedliche Exponenten,
     * so wird die Zahl mit dem kleineren Exponenten ver�ndert. Handelt es
     * sich um die kleinere Zahl, so wird die Zahl erniedrigt, bis die n�chste
     * glatte Zahl in Darstellung mit dem gr��eren Exponenten (evtl -1)
     * erreicht ist. Handelt es sich um die gr��ere Zahl, wird sie erh�ht, bis
     * die n�chste glatte Zahl in Darstellung mit dem gr��eren Exponenten
     * (evtl -1) erreicht ist. Eine Zahl wird als glatt bezeichnet, wenn die
     * Mantisse eine Null oder eine F�nf hinter dem Komma hat.
     **/
    public final static MinMax minmax( double min, double max ) {
        return minmax( min, max, new MinMax() );
    }

    public final static MinMax minmax( double min, double max, MinMax result ) {
        MantissaExponent _min = splitMantissaExponent( min, tmp0 );
        if ( _min.mantissa!=0.0 ) {
            MantissaExponent _max = splitMantissaExponent( max, tmp1 );
            if ( _max.mantissa!=0.0 ) {
                int emin = (int)_min.exponent;
                int emax = (int)_max.exponent;

                if ( emin > emax )
                    max = 0.0;
                if ( emin == emax+1 ) {
                    double base = Math.pow( 10.0, emax );
                    if ( _max.mantissa<=-5.0 )
                        max = -5.0 * base;
                    if ( _max.mantissa>-5.0 && _max.mantissa<=0.0 )
                        max = 0.0;
                    if ( _max.mantissa>0.0 && _max.mantissa<=5.0 )
                        max = 5.0 * base;
                    if ( _max.mantissa>5.0 )
                        max = 10.0 * base;
                }

                if ( emax > emin )
                    min = 0.0;
                if ( emax == emin+1 ) {
                    double base = Math.pow( 10.0, emin );
                    if ( _min.mantissa<-5.0 )
                        min = -10.0 * base;
                    if ( _min.mantissa>=-5.0 && _min.mantissa<0.0 )
                        min = -5.0 * base;
                    if ( _min.mantissa>=0.0 && _min.mantissa<5.0 )
                        min = 0.0;
                    if ( _min.mantissa>=5.0 )
                        min = 5.0 * base;
                }
            }
        }
        result.min = min;
        result.max = max;
        return result;
    }
}
