//
//  ScriptWriter.java
//  jpakma
//
//  Created by Stefan Schoenberger on Thu Dec 05 2002.
//  Copyright (c) 2002 Uni Wuerzburg. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.pme;

import de.uniwuerzburg.physik.pakma.util.IndentedTextWriter;

/* - - - - Anmerkung - - - -
*
* Der Source in den Dateien PMScriptGenerator.java, ModelScripter.java,
* EulerScripter.java, RungeKuttaScripter.java, ScriptWriter.java,
* ModelTopology.java und ModelParameters.java entstammt einer einzigen
* Datei: PMSortEngine.java. Diese �ber 2000 Zeilen lange Klasse von
* O. G��wein wurde in Einzelteile aufgespalten, um sie leichter handhaben
* zu k�nnen. Das Ziel, die Skriptgenerierung wirklich objektorientiert zu
* bekommen, wurde dabei nicht erreicht, da der urspr�ngliche Source zu
* viele Abh�ngigkeiten hatte, um sie einfach aufl�sen zu k�nnen. Vielleicht
* traut sich ja mal jemand daran...
*/

public class ScriptWriter {
    protected IndentedTextWriter txt = new IndentedTextWriter();

    public String toString() {
        return txt.toString();
    }

    /**
     * Setzt Kernprogramm-Text zur�ck auf ""
     **/
    public void reset() {
        txt.clear();
    }

    public void indent() {
        txt.indent();
    }

    public void outdent() {
        txt.outdent();
    }

    public void add( IndentedTextWriter writer ) {
        txt.add( writer );
    }
    
    /**
     * Einfache If-Bedingung
     **/
    public String ifLine( String cond, String cmd ) {
        return "if ("+cond+") then "+cmd;
    }

    /**
     * If-Bedinung mit else
     **/
    public String ifLine( String cond, String cmd, String alterCmd ) {
        return "if ("+cond+") then "+cmd+" else "+alterCmd;
    }

    /**
     * Einfache Zuweisung
     **/
    public String assignLine( String var, String expr ) {
        return var+" := "+expr+";";
    }

    /**
     * Start eines While-Blocks
     **/
    public String startWhileBlock( String cond ) {
        return "while ("+cond+") do timed";
    }

    /**
     * Ende eines While-Blocks
     **/
    public String endWhileBlock() {
        return "end";
    }

    /**
     * Start eines While-Blocks
     **/
    public String startLoopBlock( boolean timed ) {
        return timed?"loop timed begin":"loop begin";
    }

    public String startLoopBlock() {
        return startLoopBlock( true );
    }

    /**
     * Ende eines While-Blocks
     **/
    public String endLoopBlock() {
        return "end";
    }

    /**
     * Start eines If-Blocks
     **/
    public String startIfBlock( String cond ) {
        return "if ("+cond+") then begin";
    }

    /**
     * Ende eines If-Blocks
     **/
    public String endIfBlock() {
        return "end";
    }

    /**
     * Start eines Blocks
     **/
    public String startBlock() {
        return "begin";
    }

    /**
     * Ende eines Blocks
     **/
    public String endBlock() {
        return "end";
    }

    /**
     * Start eines Zeit-Blocks
     **/
    public String startTimedBlock() {
        return "timed begin";
    }

    /**
     * Einfache Anweisung
     **/
    public String commandLine( String cmd ) {
        return cmd+"();";
    }

    /**
     * Bibliothek einbeziehen
     **/
    public String includeLibary( String cmd ) {
        return "include \""+cmd+"\";";
    }

    /**
     * Start eines Unterprogramms ohne Parameter
     **/
    public String subRoutine( String s ) {
        return "sub "+s+"()";
    }

    /**
     * Globaler Ereignishandler
     **/
    public String onEvent( String event, String expr ) {
        return "onEvent( \""+event+"\", "+expr+" );";
    }
    
    /**
     * Zeilen in das Kernprogramm einf�gen
     **/
    public void addLine( String s ) {
        txt.add( s );
    }

    // -----------------------------------

    /**
     * Beginn eines While-Blocks
     **/
    public void printWhile() {
        addLine( startLoopBlock() );
        txt.indent();
    }

    /**
     * Ende eines While-Blocks
     **/
    public void printEndWhile() {
        txt.outdent();
        addLine( endLoopBlock() );
    }

    /**
     * Beginn eines If-Blocks
     **/
    public void printIf( String condStr ) {
        addLine( startIfBlock( condStr ) );
        txt.indent();
    }

    /**
     * Ende eines If-Blocks
     **/
    public void printEndIf() {
        txt.outdent();
        addLine( endIfBlock() );
    }

    /**
     * Beginn eines Blocks
     **/
    public void printBeginBlock() {
        addLine( startBlock() );
        txt.indent();
    }

    /**
     * Ende eines Blocks
     **/
    public void printEndBlock() {
        txt.outdent();
        addLine( endBlock() );
    }

    /**
     * Unterroutine definieren
     **/
    public void printSubroutine( String s ) {
        addLine( "" );
        addLine( subRoutine( s ) );
    }
}
