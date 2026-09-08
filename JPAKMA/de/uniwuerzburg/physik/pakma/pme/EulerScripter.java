//
//  EulerScripter.java
//  jpakma
//
//  Copyright (c) 2002 Uni Wuerzburg. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.pme;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;


public class EulerScripter extends ModelScripter {
    public EulerScripter() {
        this( null, null, null, null );
    }

    public EulerScripter( ScriptWriter script, WidgetModel settings,
                          ModelParameters params, ModelTopology topology ) {
        super( script, settings, params, topology );
    }

    /**
     * IntegrationsBlockEuler
     **/
    protected void printIntegrationBlockEuler() {
        printTimeIncEuler();
        printCumulateEuler();
    }

    /**
     * Sammelgr��en nach dem Pseudo-Eulerverfahren1 n�hern f�r QN
     **/
    protected void printCumulateEulerPseudo1_QN( WidgetModel wm) {
        WidgetModel wm2;
        int n = 0;
        boolean inList = inCumulateList ( wm );
        if (!inList) {
            n = topology.PMWMTimeList.getTimeIndexOfWM( wm );
            addLine( script.assignLine( wm.getDisplayName()
                                        +ModelParameters.DOUBLE_UNDERSCORE
                                        +"["+n+"]",
                                        wm.getDisplayName()
                                        +ModelParameters.DOUBLE_UNDERSCORE
                                        +"["+(n+1)+"] + d"+wm.getDisplayName()
                                        +ModelParameters.DOUBLE_UNDERSCORE+"["+(n+1)+"]" ) );
        }
    }
}

class EulerLNScripter extends EulerScripter {
    public EulerLNScripter() {
        this( null, null, null, null );
    }

    public EulerLNScripter( ScriptWriter script, WidgetModel settings,
                            ModelParameters params, ModelTopology topology ) {
        super( script, settings, params, topology );
    }

    /**
     * Erzeugt ein Kernprogramm mit Euler-Algorithmus zur N�herung der
     * Sammelgr��en und mit Linearer N�herung der Ver�nderungsgr��en
     **/
    protected void generateHeader() {
        printHeader( "JPAKMA Core-Program for Euler-algorithm" );
        printInit();
        printInitMeasure();
    }

    protected void generateBody() {
        printResetTrigger( false );
        printCheckTrigger( false );
        printMeasureEuler();
        printAdoptCumulate( false );
        printBufferVariation( ModelParameters.E_SUFFIX );
        printCalcBlock( true );
        printOutput();
        printSteer();
        printIntegrationBlockEuler();
    }

    /**
     * IntegrationsBlockEuler
     **/
    protected void printIntegrationBlockEuler() {
        printTimeIncEuler();
        printCumulateEuler();
    }
}

class EulerQNScripter extends EulerLNScripter {
    public EulerQNScripter() {
        this( null, null, null, null );
    }

    public EulerQNScripter( ScriptWriter script, WidgetModel settings,
                            ModelParameters params, ModelTopology topology ) {
        super( script, settings, params, topology );
    }

    /**
     * Erzeugt ein Kernprogramm mit Euler-Algorithmus zur N�herung der
     * Sammelgr��en und mit Quadratischer N�herung der Ver�nderungsgr��en
     **/
    protected void generateBody() {
        printResetTrigger( true );
        printCheckTrigger( true );
        printMeasureEuler_QN();
        printAdoptCumulate( true );
        printCalcBlock_QN( true );
        printPrepareForOutput_QN();
        printOutput();
        printReinforceOutput_QN();
        printSteer_QN();
        printShiftValues_QN();
        printIntegrationBlockEuler_QN();
    }
}

class EulerPseudoLNScripter extends EulerScripter {
    public EulerPseudoLNScripter() {
        this( null, null, null, null );
    }

    public EulerPseudoLNScripter( ScriptWriter script, WidgetModel settings,
                                  ModelParameters params, ModelTopology topology ) {
        super( script, settings, params, topology );
    }

    /**
     * Erzeugt ein Kernprogramm mit Pseudo-Euler-Algorithmus zur N�herung der
     * Sammelgr��en und mit Linearer N�herung der Ver�nderungsgr��en
     **/
    protected void generateHeader() {
        printHeader( "JPAKMA Core-Program for Pseudo-Euler-algorithm" );
        printInit();
        printInitMeasure();
    }

    protected void generateBody() {
        printResetTrigger( false );
        printCheckTrigger( false );
        printMeasureEuler();
        printAdoptCumulate( false );
        printBufferVariation( ModelParameters.E_SUFFIX );
        printCalcBlockPseudo( true );
        printOutput();
        printSteer();
        printIntegrationBlockEulerPseudo();
    }

    /**
     * IntegrationsBlockEulerPseudo
     **/
    protected void printIntegrationBlockEulerPseudo() {
        printTimeIncEuler();
        printCumulateEulerPseudo2();
    }

    /**
     * BerechnungsBlock f�r PseudoEuler
     **/
    protected void printCalcBlockPseudo( boolean cond ) {
        printFunction( cond, 0 );
        printCumulateVariationEulerPseudo1( 0 );
        printCumulateVariationEulerPseudo2( 0 );
        printVariation( cond, 0 );
        for ( int i = 1; i <= topology.maxTime; i++ ) {
            script.printIf( params.integrator+">="+params.integrator+"0 +"+i+"*d"+params.integrator );
            printDifferentiateVariation( ModelParameters.E_SUFFIX, i-1 );
            printFunction( cond, i );
            printCumulateVariationEuler( i );
            printVariation( cond, i );
            script.printEndIf();
        }
    }

    /**
     * Pseudo-Ver�nderungen der Sammelgr��en f�r QN
     **/
    protected void printCumulateVariationEulerPseudo1_QN( int n ) {
        WidgetModel wm;
        for ( int a = 0; a<topology.ListOfPMCumulateModels.size(); a++ ) {
            wm = (WidgetModel)topology.ListOfPMCumulateModels.get( a );
            if ( !inCumulateList ( wm ) ) {
                if ( topology.PMWMTimeList.getTimeIndexOfWM( wm ) == n ) {
                    addLine( script.assignLine( "d"+wm.getDisplayName()
                                                +ModelParameters.DOUBLE_UNDERSCORE+"["+n+"]",
                                                phi( (String)wm.get( PMWidget.ATTR_FORMULA ) ,n ) ) );
                    printCumulateEulerPseudo1_QN( wm );
                }
            }
        }
    }

    /**
     * Ver�nderungen der Sammelgr��en f�r PseudoEuler1
     **/
    protected void printCumulateVariationEulerPseudo1( int n ) {
        WidgetModel wm;
        for ( int a = 0; a<topology.ListOfPMCumulateModels.size(); a++ ) {
            wm = (WidgetModel)topology.ListOfPMCumulateModels.get( a );
            if ( !inCumulateList ( wm ) ) {
                if ( topology.PMWMTimeList.getTimeIndexOfWM( wm ) == n ) {
                    addLine( script.assignLine( "d"+wm.getDisplayName(),
                                                (String)wm.get( PMWidget.ATTR_FORMULA ) ) );
                    printCumulateEulerPseudo1(wm);
                }
            }
        }
    }

    /**
     * Ver�nderungen der Sammelgr��en f�r PseudoEuler2
     **/
    protected void printCumulateVariationEulerPseudo2( int n ) {
        WidgetModel wm;
        for ( int a = 0; a<topology.ListOfPMCumulateModels.size(); a++ ) {
            wm = (WidgetModel)topology.ListOfPMCumulateModels.get( a );
            if ( inCumulateList ( wm ) ) {
                if ( topology.PMWMTimeList.getTimeIndexOfWM( wm ) == n ) {
                    addLine( script.assignLine( "d"+wm.getDisplayName(),
                                                (String)wm.get( PMWidget.ATTR_FORMULA ) ) );
                }
            }
        }
    }

    /**
     * Sammelgr��en nach dem Pseudo Eulerverfahren n�hern
     **/
    protected void printCumulateEulerPseudo1( WidgetModel wm ) {
        WidgetModel wm2;
        boolean inList = inCumulateList( wm );
        if ( !inList ) {
            addLine( script.assignLine( wm.getDisplayName(),
                                        wm.getDisplayName()+" + d"
                                        +wm.getDisplayName() ) );
        }
    }

    /**
     * Sammelgr��en nach dem Pseudo Eulerverfahren n�hern
     **/
    protected void printCumulateEulerPseudo2() {
        WidgetModel wm;
        WidgetModel wm2;
        for ( int a = 0; a<topology.ListOfPMCumulateModels.size(); a++ ) {
            wm = (WidgetModel)topology.ListOfPMCumulateModels.get( a );
       		   boolean inList = inCumulateList( wm );
                   if ( inList ) {
                       addLine( script.assignLine( wm.getDisplayName(),
                                                   wm.getDisplayName()+" + d"
                                                   +wm.getDisplayName() ) );
                   }
        }
    }

    /**
     * Pseudo-Ver�nderungen der Sammelgr��en f�r QN
     **/
    protected void printCumulateVariationEulerPseudo2_QN( int n ) {
        WidgetModel wm;
        for ( int a = 0; a<topology.ListOfPMCumulateModels.size(); a++ ) {
            wm = (WidgetModel)topology.ListOfPMCumulateModels.get( a );
            if ( inCumulateList ( wm ) ) {
                if ( topology.PMWMTimeList.getTimeIndexOfWM( wm ) == n ) {
                    addLine( script.assignLine( "d"+wm.getDisplayName()
                                                +ModelParameters.DOUBLE_UNDERSCORE+"["+n+"]",
                                                phi( (String)wm.get( PMWidget.ATTR_FORMULA ) ,n ) ) );
                }
            }
        }
    }
}

class EulerPseudoQNScripter extends EulerPseudoLNScripter {
    public EulerPseudoQNScripter() {
        this( null, null, null, null );
    }

    public EulerPseudoQNScripter( ScriptWriter script, WidgetModel settings,
                                  ModelParameters params, ModelTopology topology ) {
        super( script, settings, params, topology );
    }

    /**
     * Erzeugt ein Kernprogramm mit Pseudo-Euler-Algorithmus zur N�herung der
     * Sammelgr��en und mit Quadratischer N�herung der Ver�nderungsgr��en
     **/
    protected void generateBody() {
        printResetTrigger_QN();
        printCheckTrigger_QN();
        printMeasureEuler_QN();
        printAdoptCumulate_QN();
        printCalcBlockPseudo_QN( true );
        printPrepareForOutput_QN();
        printOutput();
        printReinforceOutput_QN();
        printSteer_QN();
        printShiftValues_QN();
        printIntegrationBlockEulerPseudo_QN();
    }

    /**
     * BerechnungsBlock QN
     **/
    protected void printCalcBlockPseudo_QN( boolean cond ) {
        printFunction_QN( cond, 0 );
        printCumulateVariationEulerPseudo1_QN( 0 );
        printCumulateVariationEulerPseudo2_QN( 0 );
        printVariation_QN( cond, 0 );
        for ( int i = 1; i <= topology.maxTime; i++ ) {
            script.printIf( params.integrator+">="+params.integrator+"0 + "+(i+1)+"*d"+params.integrator );
            printDifferentiateVariation_QN( i-1 );
            printFunction_QN( cond, i );
            printCumulateVariationEuler_QN( i );
            printVariation_QN( cond, i );
            script.printEndIf();
        }
    }
}

class EulerEnhancedLNScripter extends EulerScripter {
    public EulerEnhancedLNScripter() {
        this( null, null, null, null );
    }

    public EulerEnhancedLNScripter( ScriptWriter script, WidgetModel settings,
                                    ModelParameters params, ModelTopology topology ) {
        super( script, settings, params, topology );
    }

    /**
     * Erzeugt ein Kernprogramm mit verbessertem Euler-Algorithmus zur
     * N�herung der Sammelgr��en und mit Linearer N�herung der
     * Ver�nderungsgr��en
     **/
    protected void generateHeader() {
        printHeader( "JPAKMA Core-Program for Enhanced Euler-algorithm" );
        printInit();
        printInitMeasure();
    }

    protected void generateBody() {
        printResetTrigger( false );
        printCheckTrigger( false );
        printMeasureEuler();
        printAdoptCumulate( false );
        printCalcBlock( true );
        printOutput();
        printSteer();
        printBufferCumulateEulerEnhanced( ModelParameters.EE_SUFFIX );
        printIntegrationBlockEuler();
        printMeasureEuler();
        printBufferVariation( ModelParameters.EE_SUFFIX );
        printCalcBlock( false );
        printIntegrationBlockEulerEnhanced( ModelParameters.EE_SUFFIX );
    }

    /**
     * IntegrationsBlockEulerEnhanced
     **/
    protected void printIntegrationBlockEulerEnhanced( String suffix ) {
        printCumulateEulerEnhanced( suffix );
    }

    /**
     * Sammelgr��en nach dem verbesserten Eulerverfahren n�hern
     **/
    protected void printCumulateEulerEnhanced( String suffix ) {
        WidgetModel wm;
        for ( int a = 0; a<topology.ListOfPMCumulateModels.size(); a++ ) {
            wm = (WidgetModel)topology.ListOfPMCumulateModels.get( a );
            addLine( script.assignLine( wm.getDisplayName(),
                                        wm.getDisplayName()
                                        +ModelParameters.DOUBLE_UNDERSCORE
                                        +suffix+"+ 0.5 * ( d"+wm.getDisplayName()
                                        +" + d"+wm.getDisplayName()
                                        +ModelParameters.DOUBLE_UNDERSCORE
                                        +suffix+" )" ) );
        }
    }
}

class EulerEnhancedQNScripter extends EulerEnhancedLNScripter {
    public EulerEnhancedQNScripter() {
        this( null, null, null, null );
    }

    public EulerEnhancedQNScripter( ScriptWriter script, WidgetModel settings,
                                    ModelParameters params, ModelTopology topology ) {
        super( script, settings, params, topology );
    }

    /**
     * Erzeugt ein Kernprogramm mit Euler-Algorithmus zur N�herung der
     * Sammelgr��en und mit Quadratischer N�herung der Ver�nderungsgr��en
     **/

    protected void generateBody() {
        printResetTrigger_QN();
        printCheckTrigger_QN();
        printMeasureEuler();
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
    }
}
