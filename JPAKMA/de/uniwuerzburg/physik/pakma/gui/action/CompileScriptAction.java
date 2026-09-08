package de.uniwuerzburg.physik.pakma.gui.action;

import java.util.*;
import java.awt.event.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.pme.script.*;


public class CompileScriptAction extends ActionStrategy {
    public void actionPerformed( ActionEvent e ) {        
        if ( e.getSource() instanceof ToolBarButton ) {
            ToolBarButton b = (ToolBarButton)e.getSource();
            View v = b.getView();
            Document doc = v.getDocument();
            Model model = doc.get( ScriptView.MODEL_SCRIPT );

            if ( model!=null ) {
                Object o = model.get( ScriptView.ATTR_SCRIPT );
                String source = o==null?"":o.toString();
                PASCLInterpreter interpreter = new PASCLInterpreter();
                addListener( interpreter, v );
                Iterator i = v.getSubViews();
                while ( i.hasNext() )
                    addListener( interpreter, (View)i.next() );
                interpreter.compile( source );
            }
        }
    }

    protected void addListener( PASCLInterpreter i, View v ) {
        if ( v instanceof PASCLEventListener )
            i.addEventListener( (PASCLEventListener)v );
    }
}


