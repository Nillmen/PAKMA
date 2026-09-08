
package de.uniwuerzburg.physik.pakma.gui.widget;

import java.util.*;
import java.awt.*;
import java.awt.event.*;
import java.awt.geom.*;
import javax.swing.*;
import de.uniwuerzburg.physik.pakma.util.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.control.*;
import de.uniwuerzburg.physik.pakma.gui.command.*;
import de.uniwuerzburg.physik.pakma.pme.script.*;

/**
 * WidgetPanel ist ein erweitertes JPanel, das als zentrale
 * Zeichenfl�che f�r die Pakma-Applikation dient. Im Unterschied zu
 * einem JPanel ist als Default kein Layout-Manager gesetzt, d.h. die
 * graphischen Objekte k�nnen pixelgenau positioniert werden.
 * Weiterhin sind Methoden vorhanden, um die Z-Reihenfolge der Objekte
 * zu manipulieren (@see WidgetPanel.moveToFront, @see
 * WidgetPanel.moveToBack).
 *
 * @see JPanel
 * @version $Revision: 1.57 $
 **/

public class WidgetPanel extends JPanel implements Observer, KeyListener {
    public final static UpdateEvent ADD_EVENT = UpdateEvent.ADD_EVENT;
    public final static UpdateEvent REMOVE_EVENT = UpdateEvent.REMOVE_EVENT;
    public final static UpdateEvent CHANGE_EVENT = UpdateEvent.CHANGE_EVENT;

    protected PlacementManager placement;
    protected WidgetModifier selected;
    protected Document doc = null;
    protected View view = null;
    protected boolean designMode = true;
    protected boolean antiAliased = true;
    private Vector listeners = null;
    private boolean locked = false;
    private String id = "";
    private AffineTransform transform = null;
    private boolean displayAll = false;

    /**
     * Der Default-Konstruktor initialisiert das Panel ohne
     * Layout-Manager, so da� die eingef�gten Komponenten pixelgenau
     * positioniert werden k�nnen (m�ssen).
     **/
    public WidgetPanel( View view ) {
        this( view, "" );
    }

    public WidgetPanel( View view, String id ) {
        this( view.getDocument(), id );
        this.view = view;
        addKeyListener( this );
    }

    public WidgetPanel( Document doc, String id ) {
        setPlacement( null );
        setLayout( null );
        setPanelID( id );
        setDocument( doc );
        setDoubleBuffered( true );
        setOpaque( true );
    }

    protected void finalize() throws Throwable {
        super.finalize();
        setDocument( null );
    }

    /**
     * Verbindet das WidgetPanel mit einem Dokument. Alle �nderungen
     * des Dokuments werden im WidgetPanel visualisiert
     *
     * @param doc ein <code>Document</code>-Exemplar, kann auch
     *            <code>null</code> sein, dann wird die bestehende
     *            Verbindung zum Dokument aufgel�st
     **/
    public void setDocument( Document doc ) {
        // erstmal reinen Tisch machen
        removeAll();
        // dann die Observable/Observer Verbindung korrigieren
        if ( this.doc!=null )
            this.doc.deleteObserver( this );
        this.doc = doc;
        if ( this.doc!=null ) {
            this.doc.addObserver( this );
            // und dann ein Update manuell ausf�hren
            update( doc, null );
        }
    }

    /**
     * Liefert das Dokument, mit dem dieses WidgetPanel verbunden ist
     *
     * @return ein <code>Document</code>-Exemplar
     **/
    public Document getDocument() {
        return doc;
    }

    /**
     * Mit der <code>setPlacement()</code>-Methode kann man die
     * Koordinatenumrechnung beim Plazieren von Widgets �ndern. Alle
     * Koordinaten von Widgets durchlaufen vor der entg�ltigen
     * Festlegung den PlacementManager, der die Koordinaten z.B. auf
     * ein Raster abbilden kann
     *
     * @param ps ein <code>PlacementManager</code>-Exemplar
     **/
    public void setPlacement( PlacementManager ps ) {
        placement = (ps==null)?new FreePlacement():ps;
    }

    /**
     * Liefert den aktiven PlacementManager
     *
     * @return ein <code>PlacementManager</code>-Exemplar
     **/
    public PlacementManager getPlacement() {
        return placement;
    }

    /**
     * Liefert die mit dem WidgetPanel verbundene View
     *
     * @return ein <code>View</code>-Exemplar
     **/
    public View getView() {
        return view;
    }

    /**
     * Die Panel-Id wird im WidgetModel gespeichert und bestimmt, in
     * welchem Panel das zugeh�rige Widget angezeigt wird: nur wenn die
     * Panel-Id im Model und in der View �bereinstimmen wird ein Widget
     * erzeugt.
     **/
    public String getPanelID() {
        return id;
    }

    public void setPanelID( String id ) {
        this.id = id;
    }

    public boolean getDisplayAll() {
        return displayAll;
    }

    public void setDisplayAll( boolean b ) {
        if ( displayAll!=b ) {
            displayAll = b;
            removeAll();
            createAll();
        }
    }
    
    public synchronized void addChangeListener( PanelEventListener listener ) {
        if ( listeners==null )
            listeners = new Vector();
        if ( !listeners.contains( listener ) )
            listeners.add( listener );
    }

    public synchronized void removeChangeListener( PanelEventListener listener ) {
        if ( listeners!=null ) {
            listeners.remove( listener );
            if ( listeners.isEmpty() )
                listeners = null;
        }
    }

    public boolean hasChangeListeners() {
        return listeners!=null;
    }

    protected void fireChangeEvent( PanelEvent event ) {
        if ( listeners!=null ) {
            Iterator i = listeners.iterator();
            while ( i.hasNext() ) {
                PanelEventListener l = (PanelEventListener)i.next();
                l.panelChangeEvent( event );
            }
        }
    }

    /**
     * Berechnet die Gr��e des von den Widgets ausgenutzten Zeichenbereich
     **/
    public Dimension getTotalSize() {
        Component[] c = getComponents();
        Rectangle2D r = new Rectangle2D.Double( 0, 0, 1, 1 );
        for ( int i=0; i<c.length; i++ )
            r = r.createUnion( c[i].getBounds() );
        return new Dimension( (int)r.getWidth(), (int)r.getHeight() );
    }

    public void scaleTo( Dimension d ) {
        if ( d==null )
            transform = null;
        else if ( d.getWidth()>0 && d.getHeight()>0 ) {
            Dimension s = getTotalSize();
            double sx = d.getWidth()/(double)s.getWidth();
            double sy = d.getHeight()/(double)s.getHeight();
            if ( sx<sy )
                sy = sx;
            else
                sx = sy;
            scale( sx, sy );
        }
    }

    public void scale( double sx, double sy ) {
        transform = AffineTransform.getScaleInstance( sx, sy );
        repaint();
    }

    public void paint( Graphics g ) {
        if ( transform!=null ) {
            Graphics2D g2d = (Graphics2D)g;
            if ( antiAliased )
                g2d.setRenderingHint( RenderingHints.KEY_ANTIALIASING,
                                      RenderingHints.VALUE_ANTIALIAS_ON );
            g2d.transform( transform );
        }
        super.paint( g );
    }

    public void paintComponent( Graphics g ) {
        super.paintComponent( g );
        if ( stampCanvas!=null )
            g.drawImage( stampCanvas, 0, 0, this );
    }

    protected int getComponentIndex( Component comp ) {
        Component[] c = getComponents();
        for ( int i=0; i<c.length; i++ )
            if ( c[i]==comp )
                return i;
        return -1;
    }

    public boolean isAntiAliased() {
        return antiAliased;
    }

    public void setAntiAliased( boolean b ) {
        antiAliased = b;
        Component[] c = getComponents();
        for ( int i=0; i<c.length; i++ ) {
            if ( c[i] instanceof Widget )
                ((Widget)c[i]).setAntiAliased( b );
        }
    }
    
    protected void updateAllZOrders() {
        Component[] c = getComponents();
        for ( int i=0; i<c.length; i++ ) {
            if ( c[i] instanceof Widget ) {
                WidgetModel m = ((Widget)c[i]).getModel();
                if ( m!=null ) {
                    int z = m.getZOrder();
                    if ( z!=i )
                        m.setZOrder( i );
                }
            }
        }
    }

    /**
     * Festlegen der z-Position eines Widgets; wird von moveToFront()
     * und moveToBack() verwendet; normalerweise sollten diese beiden
     * Funktionen ausreichen
     *
     * @param comp ein <code>Component</code>-Exemplar
     * @param index die z-Position als <code>int</code>-Wert
     *
     * @see #moveToFront( Component )
     * @see #moveToBack( Component )
     **/
    protected void setZOrder( Component comp, int index ) {
        remove( comp );
        add( comp, index );
        if ( comp instanceof Widget )
            updateAllZOrders();
        repaint();
    }

    protected int getFirstNonTopZOrder( int idx ) {
        if ( idx>=0 ) {
            Component[] c = getComponents();
            while ( idx<c.length ) {
                Component comp = c[idx++];
                if ( comp instanceof Widget ) {
                    if ( !((Widget)comp).stayOnTop() )
                        return idx;
                }
            }
        }
        return -1;
    }

    /**
     * <code>moveToFront()</code> verschiebt eine Komponente in der
     * z-Order in den Vordergrund
     **/
    public void moveToFront( Component comp ) {
        if ( comp instanceof Widget && ((Widget)comp).stayOnTop() )
            setZOrder( comp, 0 );
        else
            setZOrder( comp, getFirstNonTopZOrder( 0 ) );
    }

    /**
     * <code>moveToBack()</code> verschiebt eine Komponente in der
     * z-Order in den Hintergrund
     **/
    public void moveToBack( Component comp ) {
        if ( comp instanceof Widget && ((Widget)comp).stayOnTop() )
            setZOrder( comp, getFirstNonTopZOrder( 0 ) );
        else
            setZOrder( comp, -1 );
    }

    /**
     * <code>isOnTop()</code> stellt fest, ob eine Komponente die
     * oberste ist oder nicht (Notabene: Namensgebung ist
     * inkonsistent) (Notabene 2: die Funktion ist nicht sehr sinnvoll)
     **/
    public boolean isOnTop( Component comp ) {
        if ( getComponentCount()>0 )
            return getComponent( 0 )==comp;
        else
            return false;
    }

    /**
     * �ndert den Design-Modus f�r alle enthaltenen Widgets
     **/
    public void setDesignMode( boolean design ) {
        if ( !design )
            removeSelection();
        Component c[] = getComponents();
        for ( int i=0; i<c.length; i++ ) {
            if ( c[i] instanceof Widget )
                ((Widget)c[i]).setDesignMode( design );
        }
        this.designMode = design;
    }

    public boolean isDesignMode() {
        return designMode;
    }

    /**
     * f�gt ein Widget in dieses Panel ein, in Z-Richtung liegt es
     * vor anderen Widgets
     **/
    public void add( Widget w ) {
        add( w, 0 );
    }

    public void add( Widget w, int zorder ) {
        if ( w!=null && !rejectWidget( w ) ) {
            if ( w.getModel()!=null && !(w instanceof WidgetDecorator) )
                w.getModel().put( getWidgetKey(), w );
            w.setPanel( this );
            super.add( w, zorder );
            try {
                if ( w.getModel()!=null )
                    w.update( w.getModel(), ADD_EVENT );
            } catch ( Exception ex ) {
                EventLog.out.put( EventLog.ERROR, this,
                                  "Burp: adding widget '"+w.getName()
                                  +"' gave me a serious hiccup!" );
                ex.printStackTrace( System.err );
            }
            w.setDesignMode( designMode );
            if ( hasChangeListeners() )
                fireChangeEvent( new PanelEvent( this,
                                                 PanelEvent.ADD_WIDGET_EVENT,
                                                 w ) );
            if ( w.getModel() != null )
                updateAllZOrders();
        }
    }

    /**
     * Die Zust�ndigkeit der remove()-Methode wurde ver�ndert: nicht
     * das Parent-Objekt ist f�r die Entfernung eines Widget
     * zust�ndig, sondern das Widget-Objekt selbst, da nur dieses
     * Informationen �ber aggregierte Widget-Objekte enth�lt, die
     * ebenfalls entfernt werden m�ssen.
     *
     * Die urspr�ngliche remove()-Methode wurde in removeWidget()
     * umbenannt und sollte nur aus der remove()-Methode eines Widgets
     * aufgerufen werden. Die neue remove()-Methode delegiert die
     * Arbeit an die remove()-Methode des zu entfernenden Widgets.
     *
     * @param w das zu entfernende Widget
     **/
    public void removeWidget( Widget w ) {
        if ( w == selected )
            selected = null;
        if ( w.getModel()!=null && !(w instanceof WidgetDecorator) ) {
            w.update( w.getModel(), REMOVE_EVENT );
            w.getModel().remove( getWidgetKey() );
        }
        super.remove( w );
        if ( hasChangeListeners() )
            fireChangeEvent( new PanelEvent( this,
                                             PanelEvent.REMOVE_WIDGET_EVENT,
                                             w ) );
    }

    /**
     * Siehe removeWidget()
     *
     * @param w das zu entfernende Widget
     * @see removeWidget()
     **/
    public synchronized void remove( Widget w ) {
        if ( locked ) {
            // hmmm... die Widget-Methode remove() hat rekursiv
            // diese remove()-Methode aufgerufen, eigentlich h�tte
            // sie removeWidget() aufrufen m�ssen...
            removeWidget( w );
        } else {
            locked = true;
            w.remove();
            locked = false;
        }
    }

    /**
     * liefert die aktuelle Selektion
     **/
    public WidgetModifier getSelection() {
        return selected;
    }

    /**
     * legt einen WidgetDecorator als aktuelle Selektion fest
     **/
    public void setSelection( WidgetModifier w ) {
        removeSelection();
        this.selected = w;
    }

    /**
     * entfernt die Selektion
     **/
    public void removeSelection() {
        if ( selected!=null ) {
            // das greift zu kurz, wenn die Selection eine Gruppe
            // ist...
            selected.detach();
            remove( selected );
            selected = null;
            repaint();
        }
    }

    /**
     * entfernt die Selektion nur dann, wenn ein bestimmtes Widget selektiert
     * ist
     **/
    public void removeSelectionOn( Widget w ) {
        if ( selected!=null && selected.getModel()==w.getModel() )
            removeSelection();
    }

    public ContextMenu getContextMenu() {
        return null;
    }

    /**
     * sofern es f�r ein Model auf diesem Panel eine Visualisierung gibt,
     * liefert diese Methode das dazugeh�rige Widget-Element
     **/
    public Widget getWidget( WidgetModel model ) {
        return (Widget)model.get( getWidgetKey() );
    }

    /**
     * das ist jetzt nur mal ein Schnellschu�, zum Fixen eines Problems:
     * es gibt WidgetModels, die durch mehr als ein Widget visualisiert
     * werden, z.B. die Connections im phys. Modell. getWidget() merkt sich im
     * WidgetModel die Zuordnung von Model zu Widget, die allerdings nur bei
     * einer 1:1-Beziehung funktioniert. Daher gibt es beim L�schen von
     * Connections Probleme (Widgets werden neu erzeugt, statt gel�scht).
     * L�sung: die Zuordnung mu� 1:n-f�hig sein
     * Fix: zum Finden eines Widgets zu einem Model gehen wir alle Widgets auf
     * dem Panel durch. Da die Zahl der Widgets im Normalfall relativ klein
     * ist, tut das nicht weh. Um das Stempeln nicht zu verlangsamen (was es
     * sowieso schon ist), verwendet das die "alte" 1:1 Zuordnung weiterhin.
     **/
    protected Widget findWidget( WidgetModel model ) {
        for ( int i=0; i<getComponentCount(); i++ ) {
            Component c = getComponent( i );
            if ( c instanceof Widget ) {
                Widget w = (Widget)c;
                if ( w.getModel() == model )
                    return w;
            }
        }
        return null;
    }

    /**
     * liefert true, wenn f�r ein Model auf diesem Panel eine Visualisierung
     * existiert, ansonsten false
     **/
    public boolean hasWidget( WidgetModel model ) {
        return model.get( getWidgetKey() )!=null;
    }

    /**
     * Die <code>update()</code>-Methode wird immer dann vom Dokument
     * aufgerufen, wenn sich im Dokument �nderungen ergeben
     * haben. Standardm��ig erzeugt bzw. entfernt die update()-Methode
     * die visuellen Repr�sentationen der WidgetModels (=Widgets) �ber
     * die beiden Schablonenmethoden <code>createWidget()</code> und
     * <code>deleteWidget()</code>
     *
     * @param o ein <code>Observable</code>; das Document, mit dem das
     *          WidgetPanel verbunden ist
     * @param arg ein <code>Object</code>; optionales Argument, das
     *          vom Document �bergeben wird: ist es <code>null</code>,
     *          ist ein Ereignis aufgetreten, das das Document als
     *          Ganzes betrifft. Ansonsten ist es ein Objekt der
     *          <code>WidgetModel</code>-Klasse, an dem sich etwas
     *          ge�ndert hat
     * @see #createWidget( WidgetModel )
     * @see #deleteWidget( Widget )
     **/
    public void update( Observable o, Object arg ) {
        if ( arg==null ) {
            // entweder alle WidgetModels gel�scht oder neu geladen
            removeAll();
            createAll();
        } else {
            if ( !(arg instanceof WidgetModel) )
                return;
            // ein WidgetModel wurde neu eingef�gt oder entfernt
            WidgetModel wm = (WidgetModel)arg;
            String id = wm.getPanelID();
            if ( id==null || id.equals( getPanelID() ) || displayAll ) {
                Widget w = findWidget( wm );
                if ( w==null )
                    addWidget(  wm );
                else {
                    while ( w!=null ) {
                        deleteWidget( w );
                        w = findWidget( wm );
                    }
                }
            }
        }

        repaint();
    }

    /**
     * entfernt alle Visualisierungen und sonstigen Komponenten vom Panel
     **/
    public void removeAll() {
        removeSelection();

        Component[] comps = getComponents();
        for ( int i=0; i<comps.length; i++ ) {
            if ( comps[i] instanceof Widget )
                removeWidget( (Widget)comps[i] );
        }
        super.removeAll();
    }

    /**
     * addWidget() wird im Verlauf der update()-Methode aufgerufen um eine
     * neue Visualisierung eines Models zu erzeugen.
     **/
    protected void addWidget( WidgetModel model ) {
        model.beginTransaction();
        Widget widget = createWidget( model );
        if ( widget!=null ) {
            int order = model.getZOrder();
            //System.out.println( "order="+order+" count="+getComponentCount() );
            if ( order>=getComponentCount() )
                order = -1;
            add( widget, order );
        }
        model.endTransaction();
    }

    /**
     * createAll() erzeugt alle Visualisierungen der Models im Dokument, die
     * von diesem Panel angezeigt werden k�nnen/sollen. Dabei werden sowohl
     * die Z-Order als auch die Erzeugungsreihenfolge beachtet. Diese Methode
     * wird von update() aufgerufen.
     **/
    protected void createAll() {
        int prec = -1;
        int next_prec = 0;

        // alle anzeigbaren Models holen
        WidgetModel[] models = getAllModels();

        // die Widgets gem�� ihrem Vorrangwert erzeugen
        while ( next_prec>prec ) {
            prec = next_prec;
            for ( int i=0; i<models.length; i++ ) {
                WidgetModel wm = models[i];

                // erstmal pr�fen, ob dieses Model schon angezeigt wird,
                // wenn ja, dann tun wir nix
                Widget w = findWidget( wm );
                if ( w!=null )
                    continue;
                // Erzeugungsreihenfolge pr�fen
                int wprec = getWidgetPrecedence( wm );
                if ( wprec<prec )
                    continue;
                else if ( wprec>prec ) {
                    if ( wprec<next_prec || next_prec==prec )
                        next_prec = wprec;
                    continue;
                }
                // Widget erzeugen
                w = getWidgetPrototype( wm );
                if ( w==null || rejectWidget( w ) )
                    continue;
                addWidget( wm );
            }
        }
    }

    // nur zum Debuggen...
    private void printModelsOrder( WidgetModel[] a ) {
        for ( int idx=0; idx<a.length; idx++ )
            System.out.println( "Widget: "+a[idx].getName()
                                +" = "+a[idx].getZOrder() );
    }

    /**
     * Holt alle anzeigbaren Models aus dem Document und sortiert sie nach
     * ihrer Z-Order (die obenliegenden finden sich am Anfang des Arrays)
     **/
    protected WidgetModel[] getAllModels() {
        Vector v = new Vector( getDocument().getCount() );
        Iterator i = getDocument().getIterator();
        while ( i.hasNext() ) {
            String key = (String)i.next();
            Model m = getDocument().get( key );
            if ( !(m instanceof WidgetModel) )
                continue;
            WidgetModel wm = (WidgetModel)m;
            if ( getWidgetPrototype( wm )==null )
                continue;
            String id = wm.getPanelID();
            if ( id==null || id.equals( getPanelID() ) || displayAll )
                v.add( wm );
        }
        WidgetModel[] a = new WidgetModel[v.size()];
        for ( int idx=0; idx<a.length; idx++ )
            a[idx] = (WidgetModel)v.get( idx );

        Arrays.sort( a, new ZOrderComparator() );
        return a;
    }

    // Komparatorklasse zum Sortieren nach Z-Order
    private static class ZOrderComparator implements Comparator {
        public int compare( Object o1, Object o2 ) {
            int z1 = ((WidgetModel)o1).getZOrder();
            int z2 = ((WidgetModel)o2).getZOrder();
            if ( z1<z2 )
                return -1;
            else if ( z1>z2 )
                return 1;
            else
                return 0;
        }

        public boolean equals( Object obj ) {
            return this==obj;
        }
    }

    protected Widget getWidgetPrototype( WidgetModel model ) {
        return WidgetFactory.getPrototype( model.getClassName() );
    }

    protected int getWidgetPrecedence( WidgetModel model ) {
        return WidgetFactory.getPrecedence( model.getClassName() );
    }

    /**
     * @see #update( Observable, Object )
     **/
    protected Widget createWidget( WidgetModel model ) {
        // zum WidgetModel zugeh�riges Widget erzeugen
        Widget w = WidgetFactory.create( model.getClassName() );
        if ( w!=null ) {
            w.setModel( model );
            w.setAntiAliased( antiAliased );
        }
        return w;
    }

    /**
     * rejectWidget() wird vor dem Erzeugen einer Visualisierung eines Models
     * (=Widget) gefragt, ob dieses Widget erzeugt und damit auf dem Panel
     * angezeigt werden soll. Diese Methode kann �berschrieben werden, um
     * bestimmte Models auszublenden.
     **/
    protected boolean rejectWidget( Widget w ) {
        return false;
    }

    /**
     * @see #update( Observable, Object )
     **/
    protected void deleteWidget( Widget widget ) {
        removeSelectionOn( widget );
        remove( widget );
    }

    /**
     * erzeugt einen (f�r das Panel) eindeutigen tempor�ren Attributschl�ssel
     **/
    private String getWidgetKey() {
        return WidgetModel.TEMP_PREFIX+"widget@"+hashCode();
    }

    /**
     * liefert den Controller, der f�r die Benutzerinteraktion mit diesem
     * Panel notwendig ist
     **/
    public ControlStrategy getControl() {
        return new CanvasMouseControl();
    }

    private void printModel( WidgetModel wm, String prefix ) {
        System.out.println( prefix + wm.getName()
                            +" - "+getWidgetKey() );
        Iterator it = wm.getIterator();
        while ( it.hasNext() ) {
            String key = it.next().toString();
            System.out.println( prefix+key );
        }
        System.out.println( "" );
    }

    private void printAll() {
        Component c[] = getComponents();

        for ( int i=0; i<c.length; i++ ) {
            if ( c[i] instanceof Widget ) {
                Widget w = (Widget)c[i];
                System.out.println( "Widget "+i+":" );
                System.out.println( "Class: "+w.getClass().getName() );
                printModel( w.getModel(), "Model: " );
            }
        }
    }

    // --- 'Stempeln' von Komponenten auf das Panel ----

    private Image stampCanvas = null;

    protected Image createStampCanvas() {
        Image canvas = createImage( getWidth(), getHeight() );
        if ( canvas!=null ) {
            Graphics g = canvas.getGraphics();
            g.setColor( getBackground() );
            g.fillRect( 0, 0, getWidth(), getHeight() );
            if ( stampCanvas!=null )
                g.drawImage( stampCanvas, 0, 0, this );
        }
        return stampCanvas = canvas;
    }

    protected Image getStampCanvas() {
        return stampCanvas;
    }

    public void clearStampCanvas() {
        // etwas drastische Ma�nahme: das Stempel-Image wird komplett
        // weggeworfen. Vorteil: die Grafik-Performance steigt wenn im
        // Anschlu� daran nicht wieder gestempelt wird. Nachteil: das
        // Neubesorgen des Images kostet Zeit, mehrmaliges L�schen/Stempeln
        // zur Skriptlaufzeit ist daher nicht anzuraten
        stampCanvas = null;
        repaint();
    }

    /**
     * Die richtige Aussage zur falschen Zeit: "Chef, wir k�nnen jetzt
     * stempeln!" Antwort: "So soll es sein..."
     **/
    public void stampComponent( Component comp ) {
        if ( comp==null || !comp.isVisible() )
            return;
        if ( stampCanvas==null )
            createStampCanvas();
        if ( stampCanvas!=null ) {
            Graphics g = stampCanvas.getGraphics();
            g.translate( comp.getX(), comp.getY() );
            g.setClip( 0, 0, comp.getWidth()+1, comp.getHeight()+1 );
            comp.paint( g );
            //repaint();
        }
    }

    public void stampWidget( WidgetModel model ) {
        Widget w = getWidget( model );
        if ( w != null ) {
            // das Widget mu� auf dem aktuellen Stand sein, sonst haben wir
            // ein Synchronisationsproblem... Andererseits umgeht das den
            // Transaktionsschutz, ist also eher ein "Hack" als gutes Design.
            w.update( model, CHANGE_EVENT );
            stampComponent( w );
        }
    }

    // ---- Keyboard-Interface -----

    public boolean isRequestFocusEnabled() {
        return isDesignMode();
    }

    public void keyPressed( KeyEvent e ) {
        Command cmd = null;
        View view = getView();

        // System.out.println( "WidgetPanel.keyPressed: "+e.getKeyCode() );

        switch ( e.getKeyCode() ) {
        case KeyEvent.VK_BACK_SPACE:
        case KeyEvent.VK_DELETE:
            int mods = e.getModifiers();
            if ( (mods&KeyEvent.ALT_MASK)==0 )
                break;
            // fall through
        case KeyEvent.VK_INSERT:
            cmd = new PasteWidgetCommand( view, getDocument() );
            break;
        case KeyEvent.VK_SPACE:
            PASCLInterpreter i = (PASCLInterpreter)Application.getAttribute( "interpreter" );
            if ( i!=null ) {
                if ( i.isPaused() )
                    i.resume();
                else
                    i.pause();
            }
            break;
        }
        if ( cmd!=null )
            view.getCommandProcessor().execute( cmd );
    }

    public void keyReleased( KeyEvent e ) {
    }

    public void keyTyped( KeyEvent e ) {
    }
}

final class UpdateEvent {
    private String name;

    private UpdateEvent( String name ) {
        this.name = name;
    }

    public final static UpdateEvent ADD_EVENT = new UpdateEvent( "ADD" );
    public final static UpdateEvent REMOVE_EVENT = new UpdateEvent( "REMOVE" );
    public final static UpdateEvent CHANGE_EVENT = new UpdateEvent( "CHANGE" );
}
