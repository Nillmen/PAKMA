package de.uniwuerzburg.physik.pakma.gui.widget;

import java.util.*;
import de.uniwuerzburg.physik.pakma.util.*;
import de.uniwuerzburg.physik.pakma.model.*;


public class WidgetFactory {
    public final static int PREC_DEFAULT = 0;
    public final static int PREC_IGNORE = -1;
    private static WidgetFactory self;
    private Hashtable prototypes;
    private Hashtable prototypesShort;

    protected WidgetFactory() {
        prototypes = new Hashtable();
        prototypesShort = new Hashtable();
    }

    protected void add( String name, Widget proto, int prec ) {
        Prototype p = new Prototype( proto, prec );
        prototypes.put( name, p );
        prototypesShort.put( getShortClassName( name ), p );
    }

    protected Prototype get( String name ) {
        Object o = prototypes.get( name );
        if ( o!=null )
            return (Prototype)o;
        else
            return (Prototype)prototypesShort.get( name );
    }

    public static String getShortClassName( String cls ) {
        if ( cls==null )
            return null;
        int i = cls.lastIndexOf( '.' );
        if ( i<0 )
            return cls;
        else
            return cls.substring( i+1 );
    }

    public static WidgetFactory getInstance() {
        if ( self==null )
            self = new WidgetFactory();
        return self;
    }

    public static void add( Widget prototype ) {
        add( prototype, 0 );
    }

    public static void add( Widget prototype, int precedence ) {
        getInstance().add( prototype.getClass().getName(),
                           prototype, precedence );
    }

    public static Widget getPrototype( String name ) {
        Prototype p = getInstance().get( name );
        if ( p!=null )
            return p.widget;
        else
            return null;
    }

    public static Widget getPrototype( WidgetModel model ) {
        return getPrototype( model.getClassName() );
    }

    public static int getPrecedence( String name ) {
        Prototype p = getInstance().get( name );
        if ( p!=null )
            return p.precedence;
        else
            return -1;
    }

    public static int getPrecedence( WidgetModel model ) {
        return getPrecedence( model.getClassName() );
    }

    public static Widget create( String name ) {
        if ( name!=null ) {
            Widget w = getPrototype( name );
            if ( w!=null ) {
                try {
                    return (Widget)w.getClass().newInstance();
                } catch ( Exception e ) {
                    EventLog.out.put( EventLog.ERROR, getInstance(), 
                                      "Couldn't create instance of class '"
                                      +w.getClass().getName()+"'" );
                }
            } else if ( name.length()>0 ) {
                EventLog.out.put( EventLog.DEBUG, getInstance(),
                                  "No widget class '"+name+"' registered" );
            }
        }
        return null;
    }

    static class Prototype {
        public Widget widget;
        public int precedence;

        public Prototype( Widget w, int prec ) {
            this.widget = w;
            this.precedence = prec;
        }
    }
}
