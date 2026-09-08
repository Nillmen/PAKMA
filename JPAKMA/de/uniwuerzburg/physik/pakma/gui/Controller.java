package de.uniwuerzburg.physik.pakma.gui;

import java.awt.event.*;
import java.util.Hashtable;

import de.uniwuerzburg.physik.pakma.util.*;


/**
 * Die Controller-Klasse ist ein Teil des MVC-Musters und verwaltet
 * eine Sammlung von Listenern, die dem Controller �ber die
 * <code>addXXXListener()</code> Methoden bekannt gegeben
 * werden. Durch die <code>getXXXListener()</code> Methoden kann man
 * einen der registrierten Listener erhalten und mit einer
 * GUI-Komponente verbinden. Dies stellt jedoch <emph>nicht</emph> die
 * gew�nschte Vorgehensweise dar, da es keinen Vorteil gegen�ber
 * einzelnen Listener-Exemplaren bietet.
 *
 * Sinnvoll wird der Einsatz der Controller-Klasse erst im
 * Zusammenspiel mit der View-Klasse (der Fensterklasse dieses
 * PAKMA-Framework): die View-Klasse bietet ebenfalls
 * <code>getXXXListener()</code> Methoden an, die kleine Proxys zu den
 * entsprechenden Listener-Objekten des Controller liefern und die es
 * erm�glichen, den Controller - oder auch nur einzelne registrierte
 * Listener des Controllers - zur Laufzeit auszutauschen.
 *
 * @version $Revision: 1.3 $
 *
 * @see View
 **/

public class Controller {
    protected Hashtable mouseStrategies;
    protected Hashtable mouseMotionStrategies;
    protected Hashtable actionStrategies;

    protected MouseListener nullMouseStrategy;
    protected MouseMotionListener nullMouseMotionStrategy;
    protected ActionListener nullActionStrategy;

    public Controller() {
        mouseStrategies = new Hashtable();
        mouseMotionStrategies = new Hashtable();
        actionStrategies = new Hashtable();
        nullMouseStrategy = new NullMouseStrategy();
        nullMouseMotionStrategy = new NullMouseMotionStrategy();
        nullActionStrategy = new NullActionStrategy();
    }

    public MouseListener getMouseListener( String name ) {
        MouseListener l = (MouseListener)mouseStrategies.get( name );
        if ( l==null ) {
            EventLog.out.put( EventLog.DEBUG, this,
                              "No listener for mouse event '"
                              +name+"' registered" );
            return nullMouseStrategy;
        } else
            return l;
    }

    public boolean hasMouseListener( String name ) {
        return mouseStrategies.containsKey( name );
    }

    public void addMouseListener( String name, MouseListener l ) {
        mouseStrategies.put( name, l );
    }

    public MouseMotionListener getMouseMotionListener( String name ) {
        MouseMotionListener l = 
            (MouseMotionListener)mouseMotionStrategies.get( name );
        if ( l==null ) {
            EventLog.out.put( EventLog.DEBUG, this,
                              "No listener for mouse motion event '"
                              +name+"' registered" );
            return nullMouseMotionStrategy;
        } else
            return l;
    }

    public boolean hasMouseMotionListener( String name ) {
        return mouseMotionStrategies.containsKey( name );
    }

    public void addMouseMotionListener( String name, MouseMotionListener l ) {
        mouseMotionStrategies.put( name, l );
    }

    public ActionListener getActionListener( String name ) {
        ActionListener l = (ActionListener)actionStrategies.get( name );
        if ( l==null ) {
            EventLog.out.put( EventLog.DEBUG, this,
                              "No listener for action event '"
                              +name+"' registered" );
            return nullActionStrategy;
        } else
            return l;
    }

    public boolean hasActionListener( String name ) {
        return actionStrategies.containsKey( name );
    }

    public void addActionListener( String name, ActionListener l ) {
        actionStrategies.put( name, l );
    }

    // ---- dummy listeners ----

    protected static class NullActionStrategy implements ActionListener {
        public NullActionStrategy() {}
        public void actionPerformed( ActionEvent e ) {}
    }

    protected static class NullMouseStrategy extends MouseAdapter {
        public NullMouseStrategy() {}
    }

    protected static class NullMouseMotionStrategy extends MouseMotionAdapter {
        public NullMouseMotionStrategy() {}
    }
}    

