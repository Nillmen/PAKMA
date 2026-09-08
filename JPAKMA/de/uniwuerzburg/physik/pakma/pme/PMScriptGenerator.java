//
//  PMScriptGenerator.java
//  jpakma
//
//  Copyright (c) 2002 Uni Wuerzburg. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.pme;

import java.util.*;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.util.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
// die n�chsten zwei imports werden ben�tigt, auch wenn Eclipse beharrlich meint, das sei nicht so
import de.uniwuerzburg.physik.pakma.pme.EulerScripter;
import de.uniwuerzburg.physik.pakma.pme.RungeKuttaScripter;


/*
 * Der Source in den Dateien PMScriptGenerator.java, ModelScripter.java, EulerScripter.java,
 * RungeKuttaScripter.java, ScriptWriter.java, ModelTopology.java und ModelParameters.java
 * einer gro�en Datei (PMSortEngine.java) und wurde zur besseren �bersicht auf mehrere
 * Klassen und Dateien verteilt. Da der Ursprungssource nicht mit Blick auf Objektorientierung
 * entstanden war, sind auch die genannten Klassen nicht wirklich sauber getrennt.
 */


public class PMScriptGenerator {
    protected static ModelScripter[] scripter = {
        new EulerLNScripter(),
        new EulerEnhancedLNScripter(),
        new RungeKuttaLNScripter(),
        new EulerQNScripter(),
        new EulerEnhancedQNScripter(),
        new RungeKuttaQNScripter(),
        new EulerPseudoLNScripter(),
        new EulerPseudoQNScripter()
    };

    protected Document doc;
    protected WidgetModel settings;

    public PMScriptGenerator( Document d ) {
        doc = d;

        settings = (WidgetModel)doc.get( SettingsModel.MODEL_SETTINGS );
        if ( settings == null ) {
            settings = new SettingsModel( doc );
            doc.put( settings );
        }
    }

    public String generateScript() {
        ScriptWriter script = new ScriptWriter();

        ModelParameters params = new ModelParameters( settings );
        ModelTopology topology = new ModelTopology( doc );

        ModelScripter scr;
        if ( params.coreProgramOption>=0 && params.coreProgramOption<scripter.length )
            scr = scripter[params.coreProgramOption];
        else
            scr = scripter[0];

        scr.setDocument( doc );
        scr.setScriptWriter( script );
        scr.setModelParameters( params );
        scr.setModelTopology( topology );
        scr.setSettings( settings );
        scr.generateScript();

        printOutput2( script, params, scr );
        return script.toString();
    }

    private void printOutput2( ScriptWriter script,
                               ModelParameters params,
                               ModelScripter scripter ) {
        Vector update = new Vector();
        Vector setup = new Vector();
        Vector tidyup = new Vector();
        Vector stamp = new Vector();
        IndentedTextWriter subs = new IndentedTextWriter();
        String tmp;
        int i, stampStep = 0;

        Iterator it = doc.getIterator();
        while ( it.hasNext() ) {
            String key = (String)it.next();
            Model m = doc.get( key );
            if ( !(m instanceof WidgetModel) )
                continue;
            WidgetModel wm = (WidgetModel) m;
            Widget w = WidgetFactory.getPrototype( wm.getClassName() );
            if ( w != null )   {
                tmp = w.getScript( wm );
                if ( tmp!=null )
                    update.add( tmp );
                tmp = w.getSetupScript( wm );
                if ( tmp!=null )
                    setup.add( tmp );
                tmp = w.getTidyupScript( wm );
                if ( tmp!=null )
                    tidyup.add( tmp );
                w.getSubScript( wm, subs );
                if ( wm.getBoolean( WidgetModel.ATTR_STAMP ) )
                    stamp.add( "<"+wm.getDisplayName()+">.stamp();" );
            }
        }

        // sub updateAnimation()
        script.printSubroutine( ModelParameters.ANIMATION_SUB );
        script.printBeginBlock();
        for ( i=0; i<update.size(); i++ )
            script.addLine( update.get( i ).toString() );
        if ( stamp.size()>0 ) {
            stampStep = settings.getInt( SettingsModel.ATTR_STAMP_STEP );
            if ( stampStep>0 ) {
                if ( stampStep>1 ) {
                    script.addLine( script.ifLine( "inc( step ) mod "+stampStep+" = 1", "" ) );
                    script.printBeginBlock();
                }
                for ( i=0; i<stamp.size(); i++ )
                    script.addLine( stamp.get( i ).toString() );
                if ( stampStep>1 )
                    script.printEndBlock();
            }
        }
        script.addLine( settings.getString( SettingsModel.ATTR_UPDATE_SCRIPT, null ) );
        script.printEndBlock();

        // sub setupAnimation()
        script.printSubroutine( ModelParameters.SETUP_SUB );
        script.printBeginBlock();
        if ( stampStep>0 )
            script.addLine( script.assignLine( "step", "0" ) );
        if ( settings.getBoolean( SettingsModel.ATTR_STAMP_CLEAR ) )
            script.addLine( "clearCanvas();" );
        for ( i=0; i<setup.size(); i++ )
            script.addLine( setup.get( i ).toString() );
        script.addLine( settings.getString( SettingsModel.ATTR_SETUP_SCRIPT, null ) );
        scripter.setupMeasle( script );
        scripter.updateMeasle( script );
        script.printEndBlock();

        // sub tidyupAnimation()
        script.printSubroutine( ModelParameters.TIDYUP_SUB );
        script.printBeginBlock();
        scripter.tidyupMeasle( script );
        for ( i=0; i<tidyup.size(); i++ )
            script.addLine( tidyup.get( i ).toString() );
        script.addLine( settings.getString( SettingsModel.ATTR_TIDYUP_SCRIPT, null ) );
        script.printEndBlock();

        // subs section
        String subExts = settings.getString( SettingsModel.ATTR_SUBS_SCRIPT );
        if ( subs.length()>0 || (subExts!=null && subExts.length()>0) ) {
            script.addLine( "" );
            script.addLine( "################ Subroutines ###############" );
            if ( subExts!=null && subExts.length()>0 ) {
                script.addLine( "" );
                script.addLine( subExts );
            }
            script.add( subs );
        }
    }
}
