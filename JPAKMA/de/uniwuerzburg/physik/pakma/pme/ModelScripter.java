//
//  ModelScripter.java
//  jpakma
//
//  Copyright (c) 2002 Uni Wuerzburg. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.pme;


import java.util.StringTokenizer;
import java.util.Vector;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;

public class ModelScripter {
    protected Document doc;
    protected ScriptWriter script;
    protected WidgetModel settings;
    protected ModelParameters params;
    protected ModelTopology topology;
    protected MeasleScripter measle;

    public ModelScripter() {
        this( null, null, null, null );
    }

    public ModelScripter( ScriptWriter script, WidgetModel settings,
                          ModelParameters params, ModelTopology topology ) {
        setScriptWriter( script );
        setSettings( settings );
        setModelParameters( params );
        setModelTopology( topology );
    }

    public void setScriptWriter( ScriptWriter script ) {
        this.script = script;
    }

    public void setSettings( WidgetModel settings ) {
        this.settings = settings;
    }

    public void setModelParameters( ModelParameters params ) {
        this.params = params;
    }

    public void setModelTopology( ModelTopology topology ) {
        this.topology = topology;
    }

    public void setDocument( Document doc ) {
        this.doc = doc;
    }

    /**
     * Liefert die Namen der Models eines �bergebenen Vectors als String
     * Hilfsfunktion zum Debuggen
     **/
    protected String getNamesOfModels( Vector v ) {
        String s = "";
        WidgetModel wm;
        for ( int a = 0; a<v.size(); a++ ) {
            wm = (WidgetModel)v.get( a );
            s = s + wm.getName() + ":";
        }
        return s;
    }

    public ScriptWriter getScriptWriter() {
        return script;
    }

    public void generateScript() {
        measle = new MeasleScripter( doc, params );
        generateHeader();
        //setupMeasle();
        //updateMeasle();
        printWhile();        
        generateBody();
        printEndWhile();
        //tidyupMeasle();
        generateFooter();
    }

    protected void generateHeader() {
    }

    protected void generateBody() {
    }

    protected void generateFooter() {
    }

    protected void setupMeasle( ScriptWriter script ) {
        measle.printSetup( script );
    }

    protected void updateMeasle( ScriptWriter script ) {
        measle.printUpdate( script );
    }
    
    protected void tidyupMeasle( ScriptWriter script ) {
        measle.printTidyup( script );
    }
    
    protected void addLine( String s ) {
        script.addLine( s );
    }

    protected void printHeader( String comment ) {
        int i, l = comment.length();
        StringBuffer s = new StringBuffer( l+4 );
        for ( i=0; i<l+4; i++ )
            s.append( '#' );
        addLine( s.toString() );
        s = new StringBuffer( l+4 );
        s.append( "# " ); s.append( comment ); s.append( " #" );
        addLine( s.toString() );
        s = new StringBuffer( l+4 );
        for ( i=0; i<l+4; i++ )
            s.append( '#' );
        addLine( s.toString() );
        addLine( "" );
    }

    protected void printIncludeLibaries() {
        addLine( script.includeLibary( "lib/jpakma.inc" ) );
        addLine( "" );
    }

    protected void printGlobalEvents() {
        addLine( script.onEvent( "exit", ModelParameters.TIDYUP_SUB+"()" ) );
        addLine( "" );
    }

    protected void printInit() {
        printIncludeLibaries();
        printGlobalEvents();
        beginOuterLoop( 1 );
        printStartValues();
    }

    protected void endOuterLoop( int mode ) {
        if ( settings.getInt(  SettingsModel.ATTR_RUN_LOOP )==mode ) {
            script.outdent();
            addLine( script.endLoopBlock() );
        }
    }

    protected void beginOuterLoop( int mode ) {
        if ( settings.getInt( SettingsModel.ATTR_RUN_LOOP )==mode ) {
            addLine( script.startLoopBlock( false ) );
            script.indent();
        }
    }

    // ----------------------

    protected void printReinforceOutput_QN() {
        addLine( script.assignLine( params.integrator,
                                    params.integrator+" + "
                                    +topology.maxTime+" * d"
                                    +params.integrator ) );
    }

    /**
     * Hilfsfunktion zur Formel�bersetzung
     **/
    protected String phi( String s, int z ) {
        if ( s == null )
            return "0";
        String temp1 = "";
        String temp2 = "";
        StringTokenizer st = new StringTokenizer( s, "*+-/()[]<>=^ ", true );
        while ( st.hasMoreTokens() ) {
            temp2 = st.nextToken();
            if ( params.integrator.equals( temp2 ) )
                temp2 = "("+params.integrator+"-"+z+"*d"+params.integrator+")";
            temp1 = temp1 + temp2;
        }
        return temp1;
    }

    /**
     * Startwerte �bergeben f�r Sammelgr��en und Konstanten
     **/
    protected void printStartValues() {
        WidgetModel wm;
        String s = new String( "" );

        //Standardzahlenformat
        if ( params.numberFormat!=null )
            addLine( "format( \""+params.numberFormat+"\" );" );
        
        //ZeitVariable initialisiern
        addLine( script.assignLine( params.integrator+"0", params.integratorStart ) );
        addLine( script.assignLine( params.integrator+"Ende", params.endString ) );
        addLine( script.assignLine( params.integrator, params.integrator+"0" ) );
        addLine( script.assignLine( "d"+params.integrator, params.integratorStep ) );

        for ( int a = 0; a<topology.ListOfPMConstantModels.size(); a++ ) {
            wm = (WidgetModel)topology.ListOfPMConstantModels.get( a );
            s = (String)wm.get( PMWidget.ATTR_FORMULA );
            if ( s==null || s=="" )
                s = "0.0";
            addLine( script.assignLine( wm.getDisplayName(), s ) );
        }
        for ( int a = 0; a<topology.ListOfPMCumulateModels.size(); a++ ) {
            wm = (WidgetModel)topology.ListOfPMCumulateModels.get( a );
            s = (String)wm.get( PMWidget.ATTR_START ) ;
            if ( s==null || s=="" )
                s = "0.0";
            addLine( script.assignLine( wm.getDisplayName(), s ) );
        }
        if ( params.stepsOption )
            addLine( script.assignLine( ModelParameters.OUTPUT_COUNTER, "0" ) );
        addLine( "setTimestep( d"+params.integrator+"*"
                 +params.integratorSpeedUp+"*1000 );" );
        addLine( script.commandLine( ModelParameters.SETUP_SUB ) );
    }

    /**
     * Wertelisten Shiften speziell f�r QN
     **/
    protected void printShiftValues_QN() {
        WidgetModel wm;
        int z = 0;

        //Funktionsgr��en
        for ( int a = 0; a<topology.ListOfPMFunctionModels.size(); a++ ) {
            wm = (WidgetModel)topology.ListOfPMFunctionModels.get( a );
            for ( int b=topology.maxTime-1; b>=topology.PMWMTimeList.getTimeIndexOfWM( wm ); b-- ) {
                addLine( script.assignLine( wm.getDisplayName()
                                            +ModelParameters.DOUBLE_UNDERSCORE
                                            +"["+(b+1)+"]",
                                            wm.getDisplayName()
                                            +ModelParameters.DOUBLE_UNDERSCORE
                                            +"["+b+"]" ) );
            }
        }

        //Messwerte
        for ( int a = 0; a<topology.ListOfPMMeasureModels.size(); a++ ) {
            wm = (WidgetModel)topology.ListOfPMMeasureModels.get( a );
            if ( params.coreProgramOption == 5 )
                z = topology.maxTime;
            else
                z = topology.maxTime - 1;
            for ( int b = z; b>=0; b-- ) {
                addLine( script.assignLine( wm.getDisplayName()
                                            +ModelParameters.DOUBLE_UNDERSCORE
                                            +"["+(b+1)+"]",
                                            wm.getDisplayName()
                                            +ModelParameters.DOUBLE_UNDERSCORE
                                            +"["+b+"]" ) );
            }
        }

        //Sammelgr��en
        for ( int a = 0; a<topology.ListOfPMCumulateModels.size(); a++ ) {
            wm = (WidgetModel)topology.ListOfPMCumulateModels.get( a );
            z = java.lang.Math.max( topology.maxTime - 1,
                                    topology.PMWMTimeList.getTimeIndexOfWM( wm ) );
            // System.out.println( ""+wm.getName()+ " : "+ z );
            for ( int b = z; b>=topology.PMWMTimeList.getTimeIndexOfWM( wm ); b-- ) {
                addLine( script.assignLine( wm.getDisplayName()
                                            +ModelParameters.DOUBLE_UNDERSCORE
                                            +"["+(b+1)+"]",
                                            wm.getDisplayName()
                                            +ModelParameters.DOUBLE_UNDERSCORE
                                            +"["+b+"]" ) );
                addLine( script.assignLine( "d"+wm.getDisplayName()
                                            +ModelParameters.DOUBLE_UNDERSCORE
                                            +"["+(b+1)+"]",
                                            "d"+wm.getDisplayName()
                                            +ModelParameters.DOUBLE_UNDERSCORE
                                            +"["+b+"]"));
            }
        }

        //Ver�nderungsgr��en
        for ( int a = 0; a<topology.ListOfPMVariationModels.size(); a++ ) {
            wm = (WidgetModel)topology.ListOfPMVariationModels.get( a );
            for ( int b=topology.maxTime; b>=topology.PMWMTimeList.getTimeIndexOfWM( wm ); b-- ) {
                addLine( script.assignLine( wm.getDisplayName()
                                            +ModelParameters.DOUBLE_UNDERSCORE
                                            +"["+(b+1)+"]",
                                            wm.getDisplayName()
                                            +ModelParameters.DOUBLE_UNDERSCORE
                                            +"["+b+"]" ) );
            }
            for ( int b=topology.maxTime-1; b>=topology.PMWMTimeList.getTimeIndexOfWM( wm )+1; b-- ) {
                addLine( script.assignLine( "d"+wm.getDisplayName()
                                            +ModelParameters.DOUBLE_UNDERSCORE
                                            +"["+(b+1)+"]",
                                            "d"+wm.getDisplayName()
                                            +ModelParameters.DOUBLE_UNDERSCORE
                                            +"["+b+"]" ) );
            }
        }

        //Ausl�ser
        for ( int a = 0; a<topology.ListOfPMTriggerModels.size(); a++ ) {
            wm = (WidgetModel)topology.ListOfPMTriggerModels.get( a );
            for ( int b=topology.maxTime-1 ; b>=topology.PMWMTimeList.getTimeIndexOfWM( wm ); b-- ) {
                addLine( script.assignLine( wm.getDisplayName()
                                            +ModelParameters.DOUBLE_UNDERSCORE
                                            +"["+(b+1)+"]",
                                            wm.getDisplayName()
                                            +ModelParameters.DOUBLE_UNDERSCORE
                                            +"["+b+"]" ) );
            }
        }
    }

    /**
     * Zeit t um den Zeitschritt dt erh�hen
     **/
    protected void printTimeIncEuler() {
        addLine( script.assignLine( params.integrator, params.integrator+" + d"+params.integrator ) );
    }

    /**
     * Sammelgr��en nach dem Eulerverfahren n�hern
     **/
    protected void printCumulateEuler() {
        WidgetModel wm;
        for ( int a = 0; a<topology.ListOfPMCumulateModels.size(); a++ ) {
            wm = (WidgetModel)topology.ListOfPMCumulateModels.get( a );
            addLine( script.assignLine( wm.getDisplayName(),
                                        wm.getDisplayName()+" + d"
                                        +wm.getDisplayName() ) );
        }
    }

    /**
     * Ist Sammelgr��en in einer Abh�ngigkeitsliste einer anderen Sammelgr��e?
     **/
    protected boolean inCumulateList( WidgetModel wm ) {
        WidgetModel wm2;
        boolean inList = false;
        for ( int b = 0; b<topology.ListOfPMCumulateModels.size(); b++ ) {
            wm2 = (WidgetModel)topology.ListOfPMCumulateModels.get( b );
            if  ( wm2!=wm && topology.ListVector.containsWM2atWM( wm2, wm ) )
                inList = true;
        }
        return inList;
    }

    /**
     * IntegrationsBlockEuler f�r QN
     **/
    protected void printIntegrationBlockEuler_QN() {
        printTimeIncEuler();
        printCumulateEuler_QN();
    }

    /**
     * Sammelgr��en �bernehmen QN
     **/
    protected void printAdoptCumulate_QN() {
        WidgetModel wm;
        WidgetModel wmTo;
        WidgetModel wmFrom;
        int n = 0;
        for ( int a = 0; a<topology.ListOfPMAdoptModels.size(); a++ ) {
            wm = (WidgetModel)topology.ListOfPMAdoptModels.get( a );
            wmFrom = (WidgetModel)topology.ListOfPMAdoptModels.vFromWM.get( a );
            wmTo = (WidgetModel)topology.ListOfPMAdoptModels.vToWM.get( a );
            n = topology.PMWMTimeList.getTimeIndexOfWM( wmFrom );
            if ( WidgetFactory.getPrototype( wmFrom.getClassName() ) instanceof PMCumulateWidget ) {
                if ( (WidgetFactory.getPrototype( wmTo.getClassName() ) instanceof PMFunctionWidget)
                     || (WidgetFactory.getPrototype( wmTo.getClassName() ) instanceof PMVariationWidget) ) {
                } else {
                    addLine( script.ifLine( (String)wm.get( PMWidget.ATTR_TRIGGER_CONDITION),
                                            script.assignLine( wmTo.getDisplayName()
                                                               +ModelParameters.DOUBLE_UNDERSCORE+"["+(n)
                                                               +"]",
                                                               wmFrom.getDisplayName()
                                                               +ModelParameters.DOUBLE_UNDERSCORE+"["+(n)
                                                               +"]" ) ) );
                }
            }
        }
    }

    /**
     * IntegrationsBlockEulerPseudo f�r QN
     **/
    protected void printIntegrationBlockEulerPseudo_QN() {
        printTimeIncEuler();
        printCumulateEulerPseudo2_QN();
    }

    /**
     * IntegrationsBlockEulerEnhanced f�r QN
     **/
    protected void printIntegrationBlockEulerEnhanced_QN() {
        printCumulateEulerEnhanced_QN();
    }

    /**
     * Sammelgr��en nach dem verbesserten Eulerverfahren n�hern f�r QN
     **/
    protected void printCumulateEulerEnhanced_QN() {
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
                                        +"["+(n+1)+"]"+"+ 0.5 * ( d"
                                        +wm.getDisplayName()
                                        +ModelParameters.DOUBLE_UNDERSCORE
                                        +"["+n+"] + d"+wm.getDisplayName()
                                        +ModelParameters.DOUBLE_UNDERSCORE
                                        +"["+(n+1)+"]" ) );
        }
    }

    /**
     * Sammelgr��en nach dem Pseudo-Eulerverfahren2 n�hern f�r QN
     **/
    protected void printCumulateEulerPseudo2_QN() {
        WidgetModel wm;
        WidgetModel wm2;
        int n = 0;
        for ( int a = 0; a<topology.ListOfPMCumulateModels.size(); a++ ) {
            wm = (WidgetModel)topology.ListOfPMCumulateModels.get( a );
            boolean inList = inCumulateList ( wm );
            if (inList) {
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

    /**
     * Messung nach dem Eulerverfahren
     **/
    protected void printMeasureEuler() {
        WidgetModel wm;
        for ( int a = 0; a<topology.ListOfPMMeasureModels.size(); a++ ) {
            wm = (WidgetModel)topology.ListOfPMMeasureModels.get( a );
            if ( wm.getInt( PMWidget.ATTR_MEASURE_TYPE ) == 6 ) {
                int i = (wm.getString( PMWidget.ATTR_GUI_ELEMENT )).lastIndexOf( ' ' );
                if ( i > -1 ) {
                    addLine( script.assignLine( wm.getDisplayName(),
                                                "<"+(wm.getString( PMWidget.ATTR_GUI_ELEMENT )).substring( 0, i )
                                                +">.getValue"
                                                +(wm.getString( PMWidget.ATTR_GUI_ELEMENT )).substring( i+1 ) ) );
                } else
                    addLine( script.assignLine( wm.getDisplayName(),
                                                "<"+wm.getString( PMWidget.ATTR_GUI_ELEMENT )
                                                +">.getValue()" ) );
            } else {
                /* ----- Achtung, die Messwerte werden nun an anderer Stelle zugewiesen ---- */
                /*
                addLine( script.assignLine( PMWidget.ATTR_MEASURE_TYPE,
                                            ""+wm.getInt( PMWidget.ATTR_MEASURE_TYPE ) ) );
              //  addLine( script.commandLine( "measure_now" ) );
                addLine( script.assignLine( wm.getDisplayName(), "measuredValue" ) );
                */
            }
        }
    }
    /**
     * Messung nach dem Eulerverfahren f�r Quadratische N�herung
     **/
    protected void printMeasureEuler_QN() {
        WidgetModel wm;
        for ( int a = 0; a<topology.ListOfPMMeasureModels.size(); a++ ) {
            wm = (WidgetModel)topology.ListOfPMMeasureModels.get( a );
            if ( wm.getInt( PMWidget.ATTR_MEASURE_TYPE ) == 6 ) {
                int i = (wm.getString( PMWidget.ATTR_GUI_ELEMENT )).lastIndexOf( ' ' );
                if ( i > -1 ) {
                    addLine( script.assignLine( wm.getDisplayName(),
                                                "<"+(wm.getString( PMWidget.ATTR_GUI_ELEMENT )).substring( 0, i )
                                                +">.getValue"
                                                +(wm.getString( PMWidget.ATTR_GUI_ELEMENT )).substring( i+1 ) ) );
                } else
                    addLine( script.assignLine( wm.getDisplayName(),
                                                "<"+wm.getString( PMWidget.ATTR_GUI_ELEMENT )
                                                +">.getValue()" ) );
            } else {
                /* ----- Achtung, die Messwerte werden nun an anderer Stelle zugewiesen ---- */
                /*
                addLine( script.assignLine( PMWidget.ATTR_MEASURE_TYPE,
                                            ""+ wm.getInt( PMWidget.ATTR_MEASURE_TYPE ) ) );
           //     addLine( script.commandLine( "measure_now" ) );
                addLine( script.assignLine( wm.getDisplayName()
                                            +ModelParameters.DOUBLE_UNDERSCORE+"[0]",
                                            "measuredValue" ) );
                */
            }
        }
    }

    /**
     * Sammelgr��en f�r verbessertes Eulerverfahren merken
     **/
    protected void printBufferCumulateEulerEnhanced( String suffix ) {
        WidgetModel wm;
        for ( int a = 0; a<topology.ListOfPMCumulateModels.size(); a++ ) {
            wm = (WidgetModel)topology.ListOfPMCumulateModels.get( a );
            addLine( script.assignLine( wm.getDisplayName()
                                        +ModelParameters.DOUBLE_UNDERSCORE+suffix,
                                        wm.getDisplayName()));
            addLine( script.assignLine( "d"+wm.getDisplayName()
                                        +ModelParameters.DOUBLE_UNDERSCORE
                                        +suffix, "d"+wm.getDisplayName() ) );

        }
    }

    /**
     * Trigger zur�cksetzten
     ***/
    protected void printResetTrigger( boolean QN ) {
        WidgetModel wm;
        for ( int a = 0; a<topology.ListOfPMTriggerModels.size(); a++ ) {
            wm = (WidgetModel)topology.ListOfPMTriggerModels.get( a );
            if ( QN )
                addLine( script.assignLine( wm.getDisplayName()
                                            +ModelParameters.DOUBLE_UNDERSCORE+"[0]", "0" ) );
            else
                addLine( script.assignLine( wm.getDisplayName(), "0" ) );
        }
    }

    /**
     * Trigger �berpr�fen
     **/
    protected void printCheckTrigger( boolean QN ) {
        WidgetModel wm;
        for ( int a = 0; a<topology.ListOfPMTriggerModels.size(); a++ ) {
            wm = (WidgetModel)topology.ListOfPMTriggerModels.get( a );
            if ( QN )
                addLine( script.ifLine( (String)wm.get( PMWidget.ATTR_CONDITION ),
                                        script.assignLine( wm.getDisplayName()
                                                           +ModelParameters.DOUBLE_UNDERSCORE+"[0]", "1" ) ) );
            else
                addLine( script.ifLine( (String)wm.get( PMWidget.ATTR_CONDITION ),
                                        script.assignLine( wm.getDisplayName(), "1" ) ) );
        }
    }

    /**
     * Trigger zur�cksetzten f�r QN
     **/
    protected void printResetTrigger_QN() {
        WidgetModel wm;
        for ( int a = 0; a<topology.ListOfPMTriggerModels.size(); a++ ) {
            wm = (WidgetModel)topology.ListOfPMTriggerModels.get( a );
            addLine( script.assignLine( wm.getDisplayName()
                                        +ModelParameters.DOUBLE_UNDERSCORE
                                        +"[0]", "0" ) );
        }
    }

    /**
     * Trigger �berpr�fen f�r QN
     **/
    protected void printCheckTrigger_QN() {
        WidgetModel wm;
        for (int a = 0; a<topology.ListOfPMTriggerModels.size(); a++ ) {
            wm = (WidgetModel)topology.ListOfPMTriggerModels.get( a );
            addLine( script.ifLine( (String)wm.get( PMWidget.ATTR_CONDITION ),
                                    script.assignLine( wm.getDisplayName()
                                                       +ModelParameters.DOUBLE_UNDERSCORE+"[0]", "1" ) ) );
        }
    }

    /**
     * Sammelgr��en �bernehmen
     **/
    protected void printAdoptCumulate( boolean QN ) {
        WidgetModel wm;
        WidgetModel wmTo;
        WidgetModel wmFrom;
        for ( int a = 0; a<topology.ListOfPMAdoptModels.size(); a++ ) {
            wm = (WidgetModel)topology.ListOfPMAdoptModels.get( a );
            wmFrom = (WidgetModel)topology.ListOfPMAdoptModels.vFromWM.get( a );
            wmTo = (WidgetModel)topology.ListOfPMAdoptModels.vToWM.get( a );
            if ( WidgetFactory.getPrototype( wmFrom.getClassName() ) instanceof PMCumulateWidget ) {
                if ( (WidgetFactory.getPrototype( wmTo.getClassName() ) instanceof PMFunctionWidget)
                     || (WidgetFactory.getPrototype( wmTo.getClassName() ) instanceof PMVariationWidget) ) {
                } else {
                    if ( QN ) {
                        int n = topology.PMWMTimeList.getTimeIndexOfWM( wmFrom );
                        addLine( script.ifLine( (String)wm.get( PMWidget.ATTR_TRIGGER_CONDITION),
                                                script.assignLine( wmTo.getDisplayName()
                                                                   +ModelParameters.DOUBLE_UNDERSCORE+"["+(n)
                                                                   +"]",
                                                                   wmFrom.getDisplayName()
                                                                   +ModelParameters.DOUBLE_UNDERSCORE+"["+(n)
                                                                   +"]" ) ) );
                    } else {
                        addLine( script.ifLine( (String)wm.get( PMWidget.ATTR_TRIGGER_CONDITION ),
                                                script.assignLine( wmTo.getDisplayName(),
                                                                   wmFrom.getDisplayName() ) ) );
                    }
                }
            }
        }
    }

    /**
     * BerechnungsBlock
     **/
    protected void printCalcBlock( boolean cond ) {
        printFunction( cond, 0 );
        printCumulateVariationEuler( 0 );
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
     * Ver�nderungen der Sammelgr��en
     **/
    protected void printCumulateVariationEuler( int n ) {
        WidgetModel wm;
        for ( int a = 0; a<topology.ListOfPMCumulateModels.size(); a++ ) {
            wm = (WidgetModel)topology.ListOfPMCumulateModels.get( a );
            if ( topology.PMWMTimeList.getTimeIndexOfWM( wm ) == n ) {
                addLine( script.assignLine( "d"+wm.getDisplayName(),
                                            (String)wm.get( PMWidget.ATTR_FORMULA ) ) );
            }
        }
    }

    /**
     * Sammelgr��en nach dem Eulerverfahren n�hern f�r QN
     **/
    protected void printCumulateEuler_QN() {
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
                                        +"["+(n+1)+"] + d"+wm.getDisplayName()
                                        +ModelParameters.DOUBLE_UNDERSCORE+"["+(n+1)+"]" ) );
        }
    }

    /**
     * Ver�nderungen der Sammelgr��en f�r QN
     **/
    protected void printCumulateVariationEuler_QN( int n ) {
        WidgetModel wm;
        for ( int a = 0; a<topology.ListOfPMCumulateModels.size(); a++ ) {
            wm = (WidgetModel)topology.ListOfPMCumulateModels.get( a );
            if ( topology.PMWMTimeList.getTimeIndexOfWM( wm ) == n ) {
                addLine( script.assignLine( "d"+wm.getDisplayName()
                                     +ModelParameters.DOUBLE_UNDERSCORE+"["+n+"]",
                                     phi( (String)wm.get( PMWidget.ATTR_FORMULA ) ,n ) ) );
            }
        }
    }

    /**
     * BerechnungsBlock QN
     **/
    protected void printCalcBlock_QN( boolean cond ) {
        printFunction_QN( cond, 0 );
        printCumulateVariationEuler_QN( 0 );
        printVariation_QN( cond, 0 );
        for ( int i = 1; i <= topology.maxTime; i++ ) {
            script.printIf( params.integrator+">="
                            +params.integrator+"0 + "+(i+1)+"*d"
                            +params.integrator );
            printDifferentiateVariation_QN( i-1 );
            printFunction_QN( cond, i );
            printCumulateVariationEuler_QN( i );
            printVariation_QN( cond, i );
            script.printEndIf();
        }
    }

    /**
     * Steuergr��en ausgeben
     **/
    protected void printSteer() {
        WidgetModel wm;
        if ( topology.ListOfPMSteerModels.size()>0 ) {
            script.printIf( params.integrator+">= "+params.integrator+"0 + "+topology.maxTime
                     +"* d"+params.integrator );
            for ( int a = 0; a<topology.ListOfPMSteerModels.size(); a++ ) {
                wm = (WidgetModel)topology.ListOfPMSteerModels.get( a );
                if ( wm.getInt( PMWidget.ATTR_RELAIS ) < 2 ) {
                    addLine( script.ifLine( wm.getString( PMWidget.ATTR_RELAIS_CONDITION ),
                                     "relais( 1 );", "relais( 0 );" ) );
                    //                     wm.setInt( PMWidget.ATTR_RELAIS,
                    //                                1 - wm.getInt(PMWidget.ATTR_RELAIS ) );
                } else  {
                    addLine( script.commandLine( "bit_aus" ) );
                    addLine( script.commandLine( "output_bit" ) );
                }
            }
            script.printEndIf();
        }
    }

    /**
     * Ableiten der Ver�nderungsgr��en
     **/
    protected void printDifferentiateVariation( String suffix, int n ) {
        WidgetModel wm;
        for ( int a = 0; a<topology.ListOfPMVariationModels.size(); a++ ) {
            wm = (WidgetModel)topology.ListOfPMVariationModels.get( a );
            if ( topology.PMWMTimeList.getTimeIndexOfWM( wm ) == n ) {
                addLine( script.assignLine( "d"+wm.getDisplayName(),
                                            wm.getDisplayName()+" - "
                                            +wm.getDisplayName()
                                            +ModelParameters.DOUBLE_UNDERSCORE
                                            +suffix ) );
            }
        }
    }

    /**
     * Messwerte merken
     **/
    protected void printBufferMeasure( String suffix ) {
        WidgetModel wm;
        for ( int a = 0; a<topology.ListOfPMMeasureModels.size(); a++ ) {
            wm = (WidgetModel)topology.ListOfPMMeasureModels.get( a );
            addLine( script.assignLine( wm.getDisplayName()
                                        +ModelParameters.DOUBLE_UNDERSCORE
                                        +suffix, wm.getDisplayName() ) );
        }
    }

    /**
     * Messwerte mitteln
     **/
    protected void printAverageMeasure( String suffix1, String suffix2 ) {
        WidgetModel wm;
        for ( int a = 0; a<topology.ListOfPMMeasureModels.size(); a++ ) {
            wm = (WidgetModel)topology.ListOfPMMeasureModels.get( a );
            addLine( script.assignLine( wm.getDisplayName(),
                                        "("+wm.getDisplayName()
                                        +ModelParameters.DOUBLE_UNDERSCORE
                                        +suffix1+" + "+wm.getDisplayName()
                                        +ModelParameters.DOUBLE_UNDERSCORE+suffix2+")/2" ) );
        }
    }

    /**
     * Gemerkte Messwerte zur�ckholen
     **/
    protected void printGetBufferedMeasure( String suffix ) {
        WidgetModel wm;
        for ( int a = 0; a<topology.ListOfPMMeasureModels.size(); a++ ) {
            wm = (WidgetModel)topology.ListOfPMMeasureModels.get( a );
            addLine( script.assignLine( wm.getDisplayName(),
                                        wm.getDisplayName()
                                        +ModelParameters.DOUBLE_UNDERSCORE
                                        +suffix ) );
        }
    }

    /**
     * Steuergr��en ausgeben f�r QN
     **/
    protected void printSteer_QN() {
        WidgetModel wm;
        if ( topology.ListOfPMSteerModels.size()>0 ) {
            script.printIf( params.integrator+">= "+params.integrator+"0 + "+topology.maxTime
                     +"* d"+params.integrator );
            for ( int a = 0; a<topology.ListOfPMSteerModels.size(); a++ ) {
                wm = (WidgetModel)topology.ListOfPMSteerModels.get( a );
                if ( wm.getInt( PMWidget.ATTR_RELAIS ) < 2 ) {
                    addLine( script.ifLine( phi( (String)wm.get(PMWidget.ATTR_RELAIS),
                                                 topology.maxTime ),
                                            "relais( 1 );", "relais( 0 );" ) );
                    wm.setInt( PMWidget.ATTR_RELAIS,
                               1 - wm.getInt( PMWidget.ATTR_RELAIS ) );
                } else {
                    addLine( script.commandLine( "bit_aus" ) );
                    //fehlt noch da unklar ob verwendet werden kann:
                    addLine( script.commandLine( "output_bit" ) );
                }
            }
            script.printEndIf();
        }
    }

    /**
     * Ableiten der Ver�nderungsgr��en f�r QN
     **/
    protected void printDifferentiateVariation_QN( int n ) {
        WidgetModel wm;
        for ( int a = 0; a<topology.ListOfPMVariationModels.size(); a++ ) {
            wm = (WidgetModel)topology.ListOfPMVariationModels.get( a );
            if ( topology.PMWMTimeList.getTimeIndexOfWM( wm ) == n ) {
                addLine( script.assignLine( "d"+wm.getDisplayName()
                                            +ModelParameters.DOUBLE_UNDERSCORE+"["+(n+1)+"]",
                                            "0.5 * ("+wm.getDisplayName()
                                            +ModelParameters.DOUBLE_UNDERSCORE+"["+n+"] - "
                                            +wm.getDisplayName()
                                            +ModelParameters.DOUBLE_UNDERSCORE+"["+(n+2)+"] )" ) );
            }
        }
    }

    /**
     * Funktionsgr��en inkl. Wert�bernahmen von Funktionsgr��en und in
     * Sammelgr��en
     **/
    protected void printFunction( boolean cond, int n ) {
        WidgetModel wm;
        WidgetModel wmTo;
        WidgetModel wmFrom;
        WidgetModel wma;
        for ( int a = 0; a<topology.ListOfPMFunctionModels.size(); a++ ) {
            wm = (WidgetModel)topology.ListOfPMFunctionModels.get( a );
            if ( topology.PMWMTimeList.getTimeIndexOfWM( wm ) == n ) {
                addLine( script.assignLine( wm.getDisplayName(),
                                            (String)wm.get( PMWidget.ATTR_FORMULA ) ) );
                if ( cond ) {
                    for ( int b=0; b<topology.ListOfPMAdoptModels.size(); b++ ) {
                        if ( wm == (WidgetModel)topology.ListOfPMAdoptModels.vToWM.get( b ) ) {
                            wma = (WidgetModel)topology.ListOfPMAdoptModels.get( b );
                            wmFrom = (WidgetModel)topology.ListOfPMAdoptModels.vFromWM.get( b );
                            if ( WidgetFactory.getPrototype( wmFrom.getClassName() ) instanceof PMFunctionWidget ) {
                                addLine( script.ifLine( (String)wma.get( PMWidget.ATTR_TRIGGER_CONDITION ),
                                                 script.assignLine( wm.getDisplayName(), wmFrom.getDisplayName() ) ) );
                            }
                        }

                        if ( wm == (WidgetModel)topology.ListOfPMAdoptModels.vFromWM.get( b ) ) {
                            wmTo = (WidgetModel)topology.ListOfPMAdoptModels.vToWM.get( b );
                            if ( WidgetFactory.getPrototype( wmTo.getClassName() ) instanceof PMCumulateWidget ) {
                                wma = (WidgetModel)topology.ListOfPMAdoptModels.get( b );
                                addLine( script.ifLine( (String)wma.get( PMWidget.ATTR_TRIGGER_CONDITION ),
                                                        script.assignLine( wmTo.getDisplayName(), wm.getDisplayName() ) ) );
                            }
                        }
                    }
                }
            }
        }
    }

    /**
     * Funktionsgr��en inkl. Wert�bernahmen von Funktionsgr��en und in
     * Sammelgr��en f�r QN
     **/
    protected void printFunction_QN( boolean cond, int n ) {
        WidgetModel wm;
        WidgetModel wmTo;
        WidgetModel wmFrom;
        WidgetModel wma;
        for ( int a = 0; a<topology.ListOfPMFunctionModels.size(); a++ ) {
            wm = (WidgetModel)topology.ListOfPMFunctionModels.get( a );
            if ( topology.PMWMTimeList.getTimeIndexOfWM( wm ) == n ) {
                addLine( script.assignLine( wm.getDisplayName()
                                            +ModelParameters.DOUBLE_UNDERSCORE+"["+n+"]",
                                            phi( (String)(wm.get( PMWidget.ATTR_FORMULA ) ), n ) ) );
                if ( cond ) {
                    for ( int b=0; b<topology.ListOfPMAdoptModels.size(); b++ ) {
                        if ( wm == (WidgetModel)topology.ListOfPMAdoptModels.vToWM.get( b ) ) {
                            wma = (WidgetModel)topology.ListOfPMAdoptModels.get( b );
                            wmFrom = (WidgetModel)topology.ListOfPMAdoptModels.vFromWM.get( b );
                            if ( WidgetFactory.getPrototype( wmFrom.getClassName() ) instanceof PMFunctionWidget ) {
                                addLine( script.ifLine( (String)wma.get( PMWidget.ATTR_TRIGGER_CONDITION ),
                                                        script.assignLine( wm.getDisplayName(),
                                                                           wmFrom.getDisplayName() ) ) );
                            }
                        }

                        if ( wm == (WidgetModel)topology.ListOfPMAdoptModels.vFromWM.get( b ) ) {
                            wmTo = (WidgetModel)topology.ListOfPMAdoptModels.vToWM.get( b );
                            if ( WidgetFactory.getPrototype( wmTo.getClassName() ) instanceof PMCumulateWidget ) {
                                wma = (WidgetModel)topology.ListOfPMAdoptModels.get( b );
                                addLine( script.ifLine( (String)wma.get( PMWidget.ATTR_TRIGGER_CONDITION ),
                                                        script.assignLine( wmTo.getDisplayName(),
                                                                           wm.getDisplayName()) ) );
                            }
                        }
                    }
                }
            }
        }
    }

    /**
     * Ver�nderungsgr��en inkl. Wert�bernahmen von anderen Gr��en und in
     * Sammelgr��en
     **/
    protected void printVariation( boolean cond, int n ) {
        WidgetModel wm;
        WidgetModel wmTo;
        WidgetModel wmFrom;
        WidgetModel wma;
        for ( int a = 0; a<topology.ListOfPMVariationModels.size(); a++ ) {
            wm = (WidgetModel)topology.ListOfPMVariationModels.get( a );
            if ( topology.PMWMTimeList.getTimeIndexOfWM( wm ) == n ) {
                addLine( script.assignLine( wm.getDisplayName(),
                                            (String)wm.get(PMWidget.ATTR_FORMULA) ) );
                if ( cond ) {
                    for ( int b=0; b<topology.ListOfPMAdoptModels.size(); b++ ) {
                        if ( wm == (WidgetModel)topology.ListOfPMAdoptModels.vToWM.get( b ) ) {
                            wma = (WidgetModel)topology.ListOfPMAdoptModels.get( b );
                            wmFrom = (WidgetModel)topology.ListOfPMAdoptModels.vFromWM.get( b );
                            addLine( script.ifLine( (String)wma.get( PMWidget.ATTR_TRIGGER_CONDITION ),
                                                    script.assignLine( wm.getDisplayName(),
                                                                       wmFrom.getDisplayName() ) ) );
                        }

                        if ( wm == (WidgetModel)topology.ListOfPMAdoptModels.vFromWM.get( b ) ) {
                            wmTo = (WidgetModel)topology.ListOfPMAdoptModels.vToWM.get( b );
                            if ( WidgetFactory.getPrototype( wmTo.getClassName() ) instanceof PMCumulateWidget ) {
                                wma = (WidgetModel)topology.ListOfPMAdoptModels.get( b );
                                addLine( script.ifLine( (String)wma.get( PMWidget.ATTR_TRIGGER_CONDITION ),
                                                 script.assignLine( wmTo.getDisplayName(),
                                                                    wm.getDisplayName() ) ) );
                            }
                        }
                    }
                }
            }
        }
    }

    /**
     * Ver�nderungsgr��en inkl. Wert�bernahmen von anderen Gr��en und in
     * Sammelgr��en f�r QN
     * Unklar warum (m+1) und nicht (m)
     **/
    protected void printVariation_QN( boolean cond, int n ) {
        WidgetModel wm;
        WidgetModel wmTo;
        WidgetModel wmFrom;
        WidgetModel wma;
        int m;
        for ( int a = 0; a<topology.ListOfPMVariationModels.size(); a++ ) {
            wm = (WidgetModel)topology.ListOfPMVariationModels.get( a );
            if ( topology.PMWMTimeList.getTimeIndexOfWM( wm ) == n ) {
                addLine( script.assignLine( wm.getDisplayName()
                                            +ModelParameters.DOUBLE_UNDERSCORE
                                            +"["+n+"]",
                                            phi( (String)wm.get( PMWidget.ATTR_FORMULA ), n ) ) );
                if ( cond ) {
                    for ( int b=0; b<topology.ListOfPMAdoptModels.size(); b++ ) {
                        if ( wm == (WidgetModel)topology.ListOfPMAdoptModels.vToWM.get( b ) ) {
                            wma = (WidgetModel)topology.ListOfPMAdoptModels.get( b );
                            wmFrom = (WidgetModel)topology.ListOfPMAdoptModels.vFromWM.get( b );
                            m = topology.PMWMTimeList.getTimeIndexOfWM( wmFrom );
                            addLine( script.ifLine( (String)wma.get( PMWidget.ATTR_TRIGGER_CONDITION),
                                                    script.assignLine( wm.getDisplayName()
                                                                       +ModelParameters.DOUBLE_UNDERSCORE
                                                                       +"["+(m)+"]",
                                                                       wmFrom.getDisplayName()
                                                                       +ModelParameters.DOUBLE_UNDERSCORE
                                                                       +"["+(m)+"]" ) ) );
                        }

                        if ( wm == (WidgetModel)topology.ListOfPMAdoptModels.vFromWM.get( b ) ) {
                            wmTo = (WidgetModel)topology.ListOfPMAdoptModels.vToWM.get( b );
                            if ( WidgetFactory.getPrototype( wmTo.getClassName() ) instanceof PMCumulateWidget ) {
                                wma = (WidgetModel)topology.ListOfPMAdoptModels.get( b );
                                m = topology.PMWMTimeList.getTimeIndexOfWM( wm );
                                addLine( script.ifLine( (String)wma.get( PMWidget.ATTR_TRIGGER_CONDITION),
                                                        script.assignLine( wmTo.getDisplayName()
                                                                           +ModelParameters.DOUBLE_UNDERSCORE
                                                                           +"["+(m+1)+"]",
                                                                           wm.getDisplayName()
                                                                           +ModelParameters.DOUBLE_UNDERSCORE
                                                                           +"["+(m+1)+"]" ) ) );
                            }
                        }
                    }
                }
            }
        }
    }

    /**
     * Gepufferte Gr��en in Ausgabegr��en umwandeln
     **/
    protected void printPrepareForOutput_QN() {
        WidgetModel wm;
        int z = 0;

        //Funktionsgr��en
        for ( int a = 0; a<topology.ListOfPMFunctionModels.size(); a++ ) {
            wm = (WidgetModel)topology.ListOfPMFunctionModels.get( a );
            for ( int b=topology.maxTime; b>=topology.PMWMTimeList.getTimeIndexOfWM( wm ); b-- ) {
                addLine( script.assignLine( wm.getDisplayName(),
                                            wm.getDisplayName()
                                            +ModelParameters.DOUBLE_UNDERSCORE
                                            +"["+topology.maxTime+"]" ) );
            }
        }

        //Messwerte
        for ( int a = 0; a<topology.ListOfPMMeasureModels.size(); a++ ) {
            wm = (WidgetModel)topology.ListOfPMMeasureModels.get( a );
            if ( params.coreProgramOption == 5 )
                z = topology.maxTime;
            else
                z = topology.maxTime - 1;
            for ( int b = z; b>=0; b-- ) {
                addLine( script.assignLine( wm.getDisplayName(),
                                            wm.getDisplayName()
                                            +ModelParameters.DOUBLE_UNDERSCORE
                                            +"["+topology.maxTime+"]" ) );
            }
        }

        //Sammelgr��en
        for ( int a = 0; a<topology.ListOfPMCumulateModels.size(); a++ ) {
            wm = (WidgetModel)topology.ListOfPMCumulateModels.get( a );
            z = java.lang.Math.max( topology.maxTime,
                                    topology.PMWMTimeList.getTimeIndexOfWM( wm ) );
            //System.out.println( ""+wm.getName()+ " : "+ z );
            for ( int b = z; b>=topology.PMWMTimeList.getTimeIndexOfWM( wm ); b-- ) {
                addLine( script.assignLine( wm.getDisplayName()
                                            +ModelParameters.DOUBLE_UNDERSCORE
                                            +"["+(b+1)+"]",
                                            wm.getDisplayName()
                                            +ModelParameters.DOUBLE_UNDERSCORE
                                            +"["+b+"]" ) );
                addLine( script.assignLine( "d"+wm.getDisplayName(),
                                            "d"+wm.getDisplayName()
                                            +ModelParameters.DOUBLE_UNDERSCORE
                                            +"["+topology.maxTime+"]" ) );
            }
        }

        //Ver�nderungsgr��en
        for ( int a = 0; a<topology.ListOfPMVariationModels.size(); a++ ) {
            wm = (WidgetModel)topology.ListOfPMVariationModels.get( a );
            for ( int b=topology.maxTime; b>=topology.PMWMTimeList.getTimeIndexOfWM( wm ); b-- ) {
                addLine( script.assignLine( wm.getDisplayName()
                                            +ModelParameters.DOUBLE_UNDERSCORE
                                            +"["+(b+1)+"]",
                                            wm.getDisplayName()
                                            +ModelParameters.DOUBLE_UNDERSCORE
                                            +"["+b+"]" ) );
            }
            for ( int b=topology.maxTime-1; b>=topology.PMWMTimeList.getTimeIndexOfWM( wm )+1; b-- ) {
                addLine( script.assignLine( "d"+wm.getDisplayName(),
                                            "d"+wm.getDisplayName()
                                            +ModelParameters.DOUBLE_UNDERSCORE
                                            +"["+topology.maxTime+"]" ) );
            }
        }
        addLine( script.assignLine( params.integrator,
                                    params.integrator+" - "
                                    +topology.maxTime+" * d"+params.integrator ) );
    }

    /**
     * Ver�nderungsgr��en merken
     **/
    protected void printBufferVariation( String suffix ) {
        WidgetModel wm;
        for ( int a = 0; a<topology.ListOfPMVariationModels.size(); a++  ) {
            wm = (WidgetModel)topology.ListOfPMVariationModels.get( a );
            addLine( script.assignLine( wm.getDisplayName()
                                        +ModelParameters.DOUBLE_UNDERSCORE+suffix,
                                        wm.getDisplayName() ) );
        }
    }

    /**
     * Ausgabe der Variablen, Zuweisung der Dialogfestlegungen
     **/
    protected void printOutput() {
        if ( params.stepsOption ) {
            addLine( script.startIfBlock( ModelParameters.OUTPUT_COUNTER+" = "+params.outputTrigger ) );
            addLine( script.commandLine( ModelParameters.ANIMATION_SUB ) );
            addLine( script.assignLine( ModelParameters.OUTPUT_COUNTER, "0" ) );
            addLine( script.endIfBlock()+" else "+ModelParameters.OUTPUT_COUNTER+" +=1;" );
            //             addLine( ifLine( OUTPUT_COUNTER+" = "+outputTrigger,
            //                              "", OUTPUT_COUNTER+" +=1;" ) );
        } else
            addLine( script.commandLine( ModelParameters.ANIMATION_SUB ) );
    }

    /**
     * Ausgabe der Variablen, Zuweisung der Dialogfestlegungen
     **/
    protected void printOutput_QN() {
        WidgetModel wm;
        PMWidgetModelsVector pmWMV = new PMWidgetModelsVector( doc );
        for ( int a = 0; a<pmWMV.size(); a++ ) {
            wm = (WidgetModel)pmWMV.get( a );
            addLine( "// "+script.assignLine( wm.getDisplayName(),
                                              wm.getDisplayName()
                                              +ModelParameters.DOUBLE_UNDERSCORE
                                              +topology.maxTime ) );
            if ( (topology.ListOfPMVariationModels.contains( wm ))
                 || (topology.ListOfPMCumulateModels.contains( wm )) ) {
                addLine( "// "+"d"+script.assignLine( wm.getDisplayName(),
                                                      "d"+wm.getDisplayName()
                                                      +ModelParameters.DOUBLE_UNDERSCORE
                                                      +topology.maxTime ) );
            }
        }
    }

    /**
     * Messung initialisieren
     **/
    protected void printInitMeasure() {
        if ( topology.ListOfPMMeasureModels.size()>0 ) {
            // addLine( script.commandLine( "initMeasurement" ) );
        }
    }

    protected void printWhile() {
        script.printWhile();
    }

    /**
     * Ende eines des While-Blocks der Hauptschleife
     **/
    protected void printEndWhile() {
        addLine( script.ifLine( params.breakConditionString, "break;" ) );
        updateMeasle( script );
        script.outdent();
        addLine( script.endLoopBlock() );
        //addLine( script.commandLine( ModelParameters.TIDYUP_SUB ) );
        endOuterLoop( 1 );
    }
}
