//
//  RungeKuttaScripter.java
//  jpakma
//
//  Copyright (c) 2002 Uni Wuerzburg. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.pme;

import de.uniwuerzburg.physik.pakma.model.*;


public class RungeKuttaScripter extends ModelScripter {
    public RungeKuttaScripter() {
        this( null, null, null, null );
    }

    public RungeKuttaScripter( ScriptWriter script, WidgetModel settings,
                               ModelParameters params, ModelTopology topology ) {
        super( script, settings, params, topology );
    }
}

class RungeKuttaLNScripter extends RungeKuttaScripter {
    public RungeKuttaLNScripter() {
        this( null, null, null, null );
    }

    public RungeKuttaLNScripter( ScriptWriter script, WidgetModel settings,
                                 ModelParameters params, ModelTopology topology ) {
        super( script, settings, params, topology );
    }

    /**
     * Erzeugt ein Kernprogramm mit Runge-Kutta-Algorithmus zur N�herung der
     * Sammelgr��en und mit Linearer N�herung der Ver�nderungsgr��en
     **/
    protected void generateHeader() {
        printHeader( "JPAKMA Core-Program for Runge-Kutta-algorithm" );
        printInit();
        printInitMeasure();
    }

    protected void generateBody() {
        printResetTrigger_QN();
        printCheckTrigger_QN();
        printAdoptCumulate( false );
        printCalcBlock( true );
        printOutput();
        printSteer();
        printBufferCumulateEulerEnhanced( ModelParameters.RK_SUFFIX+"1" );
        printIntegrationBlockRungeKutta1( ModelParameters.RK_SUFFIX+"1" );
        printBufferMeasure( ModelParameters.RK_SUFFIX+"1" );
        printMeasureEuler();
        printBufferMeasure( ModelParameters.RK_SUFFIX+"2" );
        printAverageMeasure( ModelParameters.RK_SUFFIX+"1", ModelParameters.RK_SUFFIX+"2" );
        printBufferVariation( ModelParameters.E_SUFFIX );
        printCalcBlock( false );
        printBufferCumulateRungeKutta( ModelParameters.RK_SUFFIX+"2" );
        printIntegrationBlockRungeKutta2( ModelParameters.RK_SUFFIX+"1" );
        printCalcBlock( false );
        printBufferCumulateRungeKutta( ModelParameters.RK_SUFFIX+"3" );
        printIntegrationBlockRungeKutta3( ModelParameters.RK_SUFFIX+"1" );
        printGetBufferedMeasure( ModelParameters.RK_SUFFIX+"2" );
        printCalcBlock( false );
        printIntegrationBlockRungeKutta4( ModelParameters.RK_SUFFIX );
    }

    /**
     * IntegrationsBlockRungeKutta1 mit Zeiterh�hung um halben Schritt
     **/
    protected void printIntegrationBlockRungeKutta1( String suffix ) {
        printTimeIncRungeKutta();
        printCumulateRungeKutta05( suffix );
    }

    /**
     * IntegrationsBlockRungeKutta2
     **/
    protected void printIntegrationBlockRungeKutta2( String suffix ) {
        printCumulateRungeKutta05( suffix );
    }

    /**
     * IntegrationsBlockRungeKutta3 mit Zeiterh�hung um halben Schritt
     **/
    protected void printIntegrationBlockRungeKutta3( String suffix ) {
        printTimeIncRungeKutta();
        printCumulateRungeKutta1( suffix );
    }

    /**
     * IntegrationsBlockRungeKutta4
     **/
    protected void printIntegrationBlockRungeKutta4( String suffix ) {
        printCumulateRungeKutta2( suffix );
    }

    /**
     * Zeit t um den Zeitschritt 0.5*dt erh�hen f�r Runge-Kutta
     **/
    protected void printTimeIncRungeKutta() {
        addLine( script.assignLine( params.integrator,
                                    params.integrator+" + 0.5*d"+params.integrator ) );
    }

    /**
     * Sammelgr��en nach dem Runge-Kutta Verfahren n�hern
     * Gewichtung 0.5
     **/
    protected void printCumulateRungeKutta05( String suffix ) {
        WidgetModel wm;
        for ( int a = 0; a<topology.ListOfPMCumulateModels.size(); a++ ) {
            wm = (WidgetModel)topology.ListOfPMCumulateModels.get( a );
            addLine( script.assignLine( wm.getDisplayName(),
                                        wm.getDisplayName()
                                        +ModelParameters.DOUBLE_UNDERSCORE
                                        +suffix+"+ 0.5 * d"+wm.getDisplayName() ) );
        }
    }

    /**
     * Sammelgr��en nach dem Runge-Kutta Verfahren n�hern
     * Gewichtung 1
     **/
    protected void printCumulateRungeKutta1( String suffix ) {
        WidgetModel wm;
        for ( int a = 0; a<topology.ListOfPMCumulateModels.size(); a++ ) {
            wm = (WidgetModel)topology.ListOfPMCumulateModels.get( a );
            addLine( script.assignLine( wm.getDisplayName(),
                                        wm.getDisplayName()
                                        +ModelParameters.DOUBLE_UNDERSCORE
                                        +suffix+"+ d"+wm.getDisplayName() ) );
        }
    }

    /**
     * Sammelgr��en nach dem Runge-Kutta Verfahren n�hern
     * Zwischenberechnungen zusammenfassen
     **/
    protected void printCumulateRungeKutta2( String suffix ) {
        WidgetModel wm;
        for ( int a = 0; a<topology.ListOfPMCumulateModels.size(); a++ ) {
            wm = (WidgetModel)topology.ListOfPMCumulateModels.get( a );
            addLine( script.assignLine( wm.getDisplayName(),
                                        wm.getDisplayName()
                                        +ModelParameters.DOUBLE_UNDERSCORE
                                        +suffix+"1 + (d"+wm.getDisplayName()
                                        +ModelParameters.DOUBLE_UNDERSCORE
                                        +suffix+"1 + 2*d"+wm.getDisplayName()
                                        +ModelParameters.DOUBLE_UNDERSCORE
                                        +suffix+"2 + 2*d"+wm.getDisplayName()
                                        +ModelParameters.DOUBLE_UNDERSCORE
                                        +suffix+"3 + d"
                                        +wm.getDisplayName()+")/6" ) );
        }
    }

    /**
     * Sammelgr��en f�r Runge-Kutta Verfahren merken
     **/
    protected void printBufferCumulateRungeKutta( String suffix ) {
        WidgetModel wm;
        for ( int a = 0; a<topology.ListOfPMCumulateModels.size(); a++ ) {
            wm = (WidgetModel)topology.ListOfPMCumulateModels.get( a );
            addLine( script.assignLine( "d"+wm.getDisplayName()
                                        +ModelParameters.DOUBLE_UNDERSCORE
                                        +suffix, "d"+wm.getDisplayName() ) );
        }
    }
}


class RungeKuttaQNScripter extends RungeKuttaLNScripter {
    public RungeKuttaQNScripter() {
        this( null, null, null, null );
    }

    public RungeKuttaQNScripter( ScriptWriter script, WidgetModel settings,
                                 ModelParameters params, ModelTopology topology ) {
        super( script, settings, params, topology );
    }

    /**
     * Erzeugt ein Kernprogramm mit
     * Runge-Kutta-Algorithmus zur N�herung der Sammelgr��en und
     * mit Quadratischer N�herung der Ver�nderungsgr��en
     **/
    protected void generateBody() {
        printResetTrigger_QN();
        printCheckTrigger_QN();
        printMeasureEuler_QN();
        printAdoptCumulate_QN();
        printCalcBlock_QN( true );
        printPrepareForOutput_QN();
        printOutput();
        printReinforceOutput_QN();
        printSteer_QN();
        printShiftValues_QN();

        printIntegrationBlockEuler_QN();
        printMeasureEuler_QN();
        printCalcBlock_QN( false );
        printIntegrationBlockEulerEnhanced_QN();

        //printEndWhile(); Das ist wohl falsch hier, oder??

        printBufferCumulateRungeKutta_QN( ModelParameters.RK_SUFFIX+"1" );
        printIntegrationBlockRungeKutta1( ModelParameters.RK_SUFFIX+"1" );
        printBufferMeasure( ModelParameters.RK_SUFFIX+"1" );
        printMeasureEuler_QN();
        printBufferMeasure( ModelParameters.RK_SUFFIX+"2" );
        printAverageMeasure( ModelParameters.RK_SUFFIX+"1", ModelParameters.RK_SUFFIX+"2" );
        printBufferVariation( ModelParameters.E_SUFFIX );
        printCalcBlock( false );
        printBufferCumulateRungeKutta_QN( ModelParameters.RK_SUFFIX+"2" );
        printIntegrationBlockRungeKutta2( ModelParameters.RK_SUFFIX+"1" );
        printCalcBlock( false );
        printBufferCumulateRungeKutta( ModelParameters.RK_SUFFIX+"3" );
        printIntegrationBlockRungeKutta3( ModelParameters.RK_SUFFIX+"1" );
        printGetBufferedMeasure( ModelParameters.RK_SUFFIX+"2" );
        printCalcBlock( false );
        printIntegrationBlockRungeKutta4( ModelParameters.RK_SUFFIX );
    }

    /**
     * IntegrationsBlockRungeKutta1
     * mit Zeiterh�hung um halben Schritt f�r QN
     **/
    protected void printIntegrationBlockRungeKutta1_QN( String suffix ) {
        printTimeIncRungeKutta();
        printCumulateRungeKutta05_QN( suffix );
    }

    /**
     * IntegrationsBlockRungeKutta2 f�r QN
     **/
    protected void printIntegrationBlockRungeKutta2_QN( String suffix ) {
        printCumulateRungeKutta05_QN( suffix );
    }

    /**
     * IntegrationsBlockRungeKutta3
     * mit Zeiterh�hung um halben Schritt f�r QN
     **/
    protected void printIntegrationBlockRungeKutta3_QN( String suffix ) {
        printTimeIncRungeKutta();
        printCumulateRungeKutta1_QN( suffix );
    }

    /**
     * IntegrationsBlockRungeKutta4 f�r QN
     **/
    protected void printIntegrationBlockRungeKutta4_QN( String suffix ) {
        printCumulateRungeKutta2_QN( suffix );
    }

    /**
     * Sammelgr��en nach dem Runge-Kutta Verfahren n�hern
     * Gewichtung 0.5
     **/
    protected void printCumulateRungeKutta05_QN( String suffix ) {
        WidgetModel wm;
        int n = 0;
        for ( int a = 0; a<topology.ListOfPMCumulateModels.size(); a++ ) {
            wm = (WidgetModel)topology.ListOfPMCumulateModels.get( a );
            n = topology.PMWMTimeList.getTimeIndexOfWM( wm );
            addLine( script.assignLine( wm.getDisplayName()
                                        +ModelParameters.DOUBLE_UNDERSCORE
                                        +"["+n+"]",
                                        wm.getDisplayName()
                                        +ModelParameters.DOUBLE_UNDERSCORE
                                        +"["+(n+1)+"]"+"+ 0.5 * d"
                                        +wm.getDisplayName()
                                        +ModelParameters.DOUBLE_UNDERSCORE
                                        +"["+n+"]" ) );
        }
    }

    /**
     * Sammelgr��en nach dem Runge-Kutta Verfahren n�hern
     * Gewichtung 1
     **/
    protected void printCumulateRungeKutta1_QN( String suffix ) {
        WidgetModel wm;
        for (int a = 0; a<topology.ListOfPMCumulateModels.size(); a++ ) {
            wm = (WidgetModel)topology.ListOfPMCumulateModels.get( a );
            addLine( script.assignLine( wm.getDisplayName(),
                                        wm.getDisplayName()
                                        +ModelParameters.DOUBLE_UNDERSCORE
                                        +suffix+"+ d"+wm.getDisplayName() ) );
        }
    }

    /**
     * Sammelgr��en nach dem Runge-Kutta Verfahren n�hern
     * Zwischenberechnungen zusammenfassen
     **/
    protected void printCumulateRungeKutta2_QN( String suffix ) {
        WidgetModel wm;
        for ( int a = 0; a<topology.ListOfPMCumulateModels.size(); a++ ) {
            wm = (WidgetModel)topology.ListOfPMCumulateModels.get( a );
            addLine( script.assignLine( wm.getDisplayName(),
                                        wm.getDisplayName()
                                        +ModelParameters.DOUBLE_UNDERSCORE
                                        +suffix+"1 + (d"
                                        +wm.getDisplayName()
                                        +ModelParameters.DOUBLE_UNDERSCORE
                                        +suffix+"1 + 2*d"
                                        +wm.getDisplayName()
                                        +ModelParameters.DOUBLE_UNDERSCORE
                                        +suffix+"2 + 2*d"
                                        +wm.getDisplayName()
                                        +ModelParameters.DOUBLE_UNDERSCORE
                                        +suffix+"3 + d"+
                                        wm.getDisplayName()+")/6" ) );
        }
    }

    /**
     * Sammelgr��en f�r verbessertes Eulerverfahren merken
     **/
    protected void printBufferCumulateRungeKutta_QN( String suffix ) {
        WidgetModel wm;
        int n = 0;
        for ( int a = 0; a<topology.ListOfPMCumulateModels.size(); a++ ) {
            wm = (WidgetModel)topology.ListOfPMCumulateModels.get( a );
            n = topology.PMWMTimeList.getTimeIndexOfWM( wm );
            addLine( script.assignLine( "d"+wm.getDisplayName()
                                        +ModelParameters.DOUBLE_UNDERSCORE
                                        +suffix,
                                        "d"+wm.getDisplayName()
                                        +ModelParameters.DOUBLE_UNDERSCORE
                                        +"["+n+"]" ) );
        }
    }
}
