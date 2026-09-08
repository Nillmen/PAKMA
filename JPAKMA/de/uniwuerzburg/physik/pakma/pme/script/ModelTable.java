package de.uniwuerzburg.physik.pakma.pme.script;

import java.util.*;
import de.uniwuerzburg.physik.pakma.model.*;


public class ModelTable implements Observer {
    private PASCLInterpreter interpreter;
    private Document doc;
    private Hashtable models;

    public ModelTable( PASCLInterpreter interpreter ) {
        this.interpreter = interpreter;
        this.doc = null;
        this.models = new Hashtable();
        setDocument( interpreter.getDocument() );
    }

    public boolean setDocument( Document doc ) {
        if ( doc!=null )
            doc.deleteObserver( this );
        this.doc = doc;
        if ( doc!=null )
            doc.addObserver( this );
        return resolveAll();
    }

    public Document getDocument() {
        return doc;
    }

    protected boolean resolveAll() {
        Enumeration e = models.elements();
        while ( e.hasMoreElements() ) {
            ModelEntry m = (ModelEntry)e.nextElement();
            boolean b = m.resolve( doc );
        }

        return true;
    }

    public Vector getAllModelEntries() {
        Vector v = new Vector( models.size() );
        Enumeration e = models.elements();
        while ( e.hasMoreElements() ) {
            ModelEntry m = (ModelEntry)e.nextElement();
            v.add( m );
        }
        return v;
    }
    
    public ModelEntry lookup( String name ) {
        ModelEntry m = (ModelEntry)models.get( name );
        if ( m==null )
            models.put( name, m = new ModelEntry( name ) );
        return m;
    }

    public void update( Observable o, Object arg ) {
        resolveAll();
    }

    public class ModelEntry {
        protected String name;
        protected Model model;

        public ModelEntry( String name ) {
            this.name = name;
            this.model = null;
        }

        public String getName() {
            return name;
        }

        public Model getModel() {
            return model;
        }

        public boolean resolve( Document doc ) {
            model = null;
            if ( doc==null )
                return false;
            model = doc.get( name );
            if ( !(model instanceof WidgetModel) )
                model = null;
            return model!=null;
        }
    }
}
