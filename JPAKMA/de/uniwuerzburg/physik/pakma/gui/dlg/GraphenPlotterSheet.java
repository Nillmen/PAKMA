package de.uniwuerzburg.physik.pakma.gui.dlg;

import java.awt.event.*;
import javax.swing.*;
import java.util.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.widget.graphwidget.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.util.*;
import de.uniwuerzburg.physik.pakma.gui.command.*;

public class GraphenPlotterSheet extends PropertyDialogSheet
{
    // Vectors fuer Skalen und Graphen
    protected Vector vSkalaName = new Vector();
    protected Vector vGraphName = new Vector();

    // Listen fuer die Skalen und Graphen
    protected JList lSkala = new JList();
    protected JList lGraph = new JList();

    // Knoepfe zum Skalen/Graphen erzeugen
    private JButton bNewSkala = new JButton( LT( "New..." ) );
    private JButton bNewGraph = new JButton( LT( "New..." ) );

    // Knoepfe zum Editieren einer Skala / Graphen
    private JButton bEditSkala = new JButton( LT( "Edit..." ) );
    private JButton bEditGraph = new JButton( LT( "Edit..." ) );
    private JButton bDeleteSkala = new JButton( LT( "Delete" ) );
    private JButton bDeleteGraph = new JButton( LT( "Delete" ) );

    public GraphenPlotterSheet( PropertyDialog owner, String title ) {
        super( owner, title );
        final Model model = owner.getModel();
        final WidgetModel wm = (WidgetModel)model;

        // Knoepfe vorbereiten
        bNewSkala.setEnabled( true );
        bNewGraph.setEnabled( true );
        bEditSkala.setEnabled( false );
        bEditGraph.setEnabled( false );
        bDeleteSkala.setEnabled( false );
        bDeleteGraph.setEnabled( false );

        // ActionListener hinzufuegen
        bNewSkala.addActionListener( new ActionListener(){
            public void actionPerformed( ActionEvent e ){
                createNewScale( wm );
                loadProperties( model );
            }});
        bEditSkala.addActionListener( new ActionListener(){
            public void actionPerformed( ActionEvent e ){
                openSkalenDialog();
                loadProperties( getOwner().getModel() );
            }});
        bDeleteSkala.addActionListener( new ActionListener(){
            public void actionPerformed( ActionEvent e ){
                if ( vSkalaName.size()==1 && vGraphName.size()>0 ) {
                    System.err.println( "Skala kann nicht geloescht werden, da noch Graphen existieren" );
                    return;
                }
                deleteScale( wm );
                loadProperties( model );
            }});
        bNewGraph.addActionListener( new ActionListener(){
            public void actionPerformed( ActionEvent e ){
                createNewCurve( wm );
                loadProperties( model );
            }});
        bEditGraph.addActionListener( new ActionListener(){
            public void actionPerformed( ActionEvent e ){
                openGraphenDialog();
                loadProperties( model );
            }});
        bDeleteGraph.addActionListener( new ActionListener(){
            public void actionPerformed(ActionEvent e){
                deleteCurve( wm );
                loadProperties( model );
            }});

        lSkala.setVisibleRowCount( 5 );
        lSkala.setFixedCellWidth( 20 );
        lSkala.setSelectionMode( ListSelectionModel.SINGLE_SELECTION );
        lGraph.setVisibleRowCount( 5 );
        lGraph.setFixedCellWidth( 20 );
        lGraph.setSelectionMode( ListSelectionModel.SINGLE_SELECTION );

        setLayout( new TableLayout( "ff", 10 ) );

        JPanel pSkala = new JPanel( new TableLayout( "f" ) );
        pSkala.setBorder( BorderFactory.createTitledBorder( LT( "Scale" ) ) );
        pSkala.add( new JScrollPane( lSkala ) );
        pSkala.add( bNewSkala );
        pSkala.add( bEditSkala );
        pSkala.add( bDeleteSkala );

        JPanel pGraph = new JPanel( new TableLayout( "f" ) );
        pGraph.setBorder( BorderFactory.createTitledBorder( LT( "Graph" ) ) );
        pGraph.add( new JScrollPane( lGraph ) );
        pGraph.add( bNewGraph );
        pGraph.add( bEditGraph );
        pGraph.add( bDeleteGraph );

        add( pSkala );
        add( pGraph );
    }
  
    public void createNewScale( WidgetModel wm ) {
        Command cmd = new GraphCreateScaleCommand( wm );
        cmd.execute( null ); 
    }
  
    public void createNewCurve( WidgetModel wm ) {
        Command cmd = new GraphCreateCurveCommand( wm, 0 );
        cmd.execute( null ); 
    }

    public void deleteScale( WidgetModel wm ) {
        int i = lSkala.getSelectedIndex();
        Command cmd = new GraphDeleteScaleCommand( wm, i );
        cmd.execute( null ); 
    }

    public void deleteCurve( WidgetModel wm ) {
        int i = lGraph.getSelectedIndex();
        Command cmd = new GraphDeleteCurveCommand( wm, i );
        cmd.execute( null ); 
    }

    public void loadProperties(Model model) {
        WidgetModel wm = (WidgetModel)model;
        Widget widget = WidgetFactory.getPrototype( wm );
        //Skalen und Kurven werden in derselben Reihenfolge in die Listen
        //eingetragen, wie sie in GraphWidget.scales bzw. GraphWidget.curves
        //stehen:
        String id;
        vSkalaName.clear();
        vGraphName.clear();
        GraphScale[] scales = ( (GraphWidget) widget).getScalesArray();
        GraphCurve[] curves = ( (GraphWidget) widget).getCurvesArray();
        for ( int i=0; i<scales.length; i++ ) {
            id = GraphWidget.ATTR_SCALES + i + GraphWidget.INFIX + GraphScale.ATTR_NAME;
            if ( wm.contains( id ) )
                vSkalaName.add( wm.getString( id ) );
            else
                break;	
        }
        for ( int i=0; i<curves.length; i++ ) {
            id = GraphWidget.ATTR_CURVES + i + GraphWidget.INFIX + GraphCurve.ATTR_NAME;
            if ( wm.contains( id ) )
                vGraphName.add( wm.getString( id ) );
            else
                break;
        }
        lSkala.setListData( vSkalaName );
        lSkala.setSelectedIndex( vSkalaName.size() - 1 );
        lGraph.setListData( vGraphName );
        lGraph.setSelectedIndex( vGraphName.size() - 1 );
        bEditSkala.setEnabled( vSkalaName.size() > 0 );
        bEditGraph.setEnabled( vGraphName.size() > 0 );
        bNewGraph.setEnabled( vSkalaName.size() > 0 );
        bDeleteSkala.setEnabled( vSkalaName.size() > 0 );
        bDeleteGraph.setEnabled( vGraphName.size() > 0 );
    }

    public void saveProperties( Model model ) {
    }

    public Vector getSkalaName() {
        return vSkalaName;
    }

    //Ruft den SkalenDialog fuer die ausgewaehlte Skala auf.
    //Achtung: Die Identitaet der Skala wird aus ihrem Index in der Liste abgeleitet.
    private void openSkalenDialog() {
        int i = lSkala.getSelectedIndex();
        if ( i<0 )
            return;
        String id = GraphWidget.ATTR_SCALES + i + GraphWidget.INFIX;
        SkalenProperties sp = new SkalenProperties( this, id );
        sp.show();
    }

    //Ruft den GraphenDialog fuer den ausgewaehlten Graph auf.
    //Achtung: Die Identitaet des Graphen wird aus seinem Index in der Liste abgeleitet.
    private void openGraphenDialog() {
        int i = lGraph.getSelectedIndex();
        if ( i<0 )
            return;
        String id = GraphWidget.ATTR_CURVES + i + GraphWidget.INFIX;
        GraphenProperties gp = new GraphenProperties( this, id );
        gp.show();
    }
}
