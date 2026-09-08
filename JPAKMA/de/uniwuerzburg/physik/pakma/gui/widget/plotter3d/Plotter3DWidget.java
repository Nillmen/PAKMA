package de.uniwuerzburg.physik.pakma.gui.widget.plotter3d;

import java.awt.Color;
import java.awt.Dimension;
import java.awt.Graphics;
import java.awt.Graphics2D;
import java.awt.Point;
import java.awt.event.ActionEvent;
import java.awt.event.ActionListener;
import java.awt.event.ComponentAdapter;
import java.awt.event.ComponentEvent;
import java.awt.event.MouseAdapter;
import java.awt.event.MouseEvent;
import java.awt.event.MouseMotionAdapter;
import java.util.Observable;
import java.util.Observer;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;

/**
 * Diese Klasse stellt einen 3D-Plotter dar
 */
public class Plotter3DWidget extends ImageWidget implements Observer
{
	public final static int DEFAULT_X = 10;	// Standardgr��e des Daten-Arrays
	public final static int DEFAULT_Y = 10;

  private double[][] wertArray = new double[DEFAULT_X][DEFAULT_Y];           // Zweidimensionales Array, das die Me�daten enth�lt
  private Point3D light;
  private Engine3D engine;  // 3D-Engine mit View-Parametern
  private Transform3D worldTransform = new Transform3D();  // Beschreibt die Drehung der Ansicht
	private Scale3D scale;	// Das 3D-Koordiantensystem
	private Graph3D graph;  // Der Graph als 3D-Objekt
	private int drawMode;  // Die Darstellungsart f�r den Graphen; WIREFRAME, HIDDEN_LINE_REMOVAL oder FLAT_SHADING
  private int width, height;              // Breite und H�he des Panels
  private double aperture;
  private MouseEvent oldE;                // Vorheriges MouseEvent
  private int fps = 0;                    // Z�hler f�r frames

  private final boolean FPS_COUNTER = false;  // Frames per second z�hlen

  public final static int MESH_SIZE = 1000;			// Seitenl�nge des Datenfeldes im 3D-Raum

//	public final static int MAX_X = 30;			// Maximale Gr��e des Daten-Arrays
//	public final static int MAX_Y = 30;

	public final static String ATTR_POINTARRAY = "ptarray";
	public final static String ATTR_X = "x";
	public final static String ATTR_Y = "y";
	public final static String NUM_X = "numx";
	public final static String NUM_Y = "numy";
	
	public Plotter3DWidget() {
		this(null, 1000, Engine3D.FLAT_SHADING, new Point3D(1,0,1), 10, 10, 10);
		this.worldTransform.rotateZ(35); // Beliebige Standardeinstellung
		this.worldTransform.rotateX(-35);
	}

/**
 * Konstruktor
 * @param daten Ein Datenquelle3D-Objekt
 * @param aperture Parameter f&uml;r die Projektion; entspricht dem &Ouml;ffnungswinkel des Objektivs
 * @param drawMode Darstellungsart WIREFRAME, HIDDEN_LINE_REMOVAL oder FLAT_SHADING sind m&ouml;glich
 * @param light Ein Point3D-Object, das den Lichtvektor darstellt
 */
 public Plotter3DWidget(WidgetModel model, double aperture, int drawMode, Point3D light, int xTicks, int yTicks, int zTicks)
  {
		setBackground(Color.white); // Standardfarben setzen
    setForeground(Color.black);
    
		//?
		// setBorder(BorderFactory.createLoweredBevelBorder());
		
		this.width = getWidth();
    this.height = getHeight();
    this.aperture = aperture;
    this.engine = new Engine3D(aperture, light);
//		this.wertArray = new double[MAX_X][MAX_Y];
		this.scale = new Scale3D(engine, xTicks, yTicks, zTicks);
		this.drawMode = drawMode;
		this.graph = new Graph3D(engine, drawMode, wertArray);
		
		this.addMouseListener(new MouseAdapter()
    {
      public void mousePressed(MouseEvent e)
      {
        reactOnMouse(e, true);
      }
    });
    this.addMouseMotionListener(new MouseMotionAdapter()
    {
      public void mouseDragged(MouseEvent e)
      {
        reactOnMouse(e, false);
        repaint(5);
      }
    });

    this.addComponentListener (new ComponentAdapter() // Wenn Panelgr��e ge�ndert, repaint
    {
      public void componentResized(ComponentEvent e)
      {
        width = getWidth();
        height = getHeight();
        repaint(5);
      }
    });

    if (FPS_COUNTER == true)
    {
      javax.swing.Timer t = new javax.swing.Timer (1000, new ActionListener()
      {
        public void actionPerformed(ActionEvent e)
        {
          System.out.println("FPS: "+fps);
          fps = 0;
        }
      });
      t.start();
    }
  }


	public void initializeModel( WidgetModel wm, Point pos, Dimension size )
	{
    super.initializeModel( wm, pos, size );

		wm.setInt(NUM_X, DEFAULT_X);
		wm.setInt(NUM_Y, DEFAULT_Y);
		      
   	for (int x=0; x < DEFAULT_X; ++x)
		{
			for (int y=0; y < DEFAULT_Y; ++y)
			{
				wm.setDouble(ATTR_POINTARRAY+ATTR_X+x+ATTR_Y+y, 0);
			}
		}
	}

	public void setup()
	{
    super.setup();

		int numX = model.getInt(NUM_X);
		int numY = model.getInt(NUM_Y);
		this.wertArray = new double[numX][numY];
		
		this.graph = new Graph3D(engine, this.drawMode, this.wertArray);
	}

 /**
 * Diese Methode wird aufgerufen, wenn neue Daten bereitstehen und ein Aktualisierung der Anzeige n�tig ist
 * @param o Datenquelle-Objekt, das die darzustellenden Daten liefert
 * @param arg wird nicht verwendet
 */
  public void update(Observable o)
  {
		super.update(o);
   	WidgetModel model = getModel();
		
		int numX = model.getInt(NUM_X);
		int numY = model.getInt(NUM_Y);
		
		int arrayX = this.wertArray.length;
		int arrayY = this.wertArray[0].length;
		
		// Wenn Arraygr��e ge�ndert, Array neu anlegen
		if ((numX != arrayX) || (numY != arrayY))
		{
			this.wertArray = new double[numX][numY];
		}
		
		for (int x=0; x < numX; ++x)
		{
			for (int y=0; y < numY; ++y)
			{
				wertArray[x][y] = model.getDouble(ATTR_POINTARRAY+ATTR_X+x+ATTR_Y+y);
			}
		}
		
		this.graph.updateData(this.wertArray);  // Graph mit neuen Daten versorgen
    repaint(5);
  }

/**
 * Zeichnung aktualisieren
 * @param g Referenz auf Graphikkontext
 */
  public void paintComponent(Graphics g)
  {
		fps++;
		Graphics myGraphics = g.create(); // Kopie anfertigen

    super.paintComponent(myGraphics);

		myGraphics.translate(width/2, height/2);

		int mindim = (width < height) ? width : height; // Minimum von width, height
		double scl = .5 * (mindim / ((aperture*MESH_SIZE)/(aperture+MESH_SIZE)));
    ((Graphics2D)myGraphics).scale(scl, scl);
		
		// Alles nach hinten schieben
		this.worldTransform.translate(0, MESH_SIZE, 0);
		
		// Koordiantensystem immer zuerst malen
		this.scale.transform(worldTransform);
		this.scale.draw(myGraphics);
			      
		// Dann erst den Graphen zeichnen
		this.graph.transform(worldTransform);
		this.graph.draw(myGraphics);

		// Verschiebung r�ckg�ngig machen
		this.worldTransform.translate(0, -MESH_SIZE, 0);
		
		myGraphics.translate(-width/2, -height/2);
	
		
  }

  // wird vom Mouse-Listener aufgerufen, um die Drehwinkel zu aktualisieren
  protected void reactOnMouse(MouseEvent e, boolean ButtonPressed)
  {
    if (ButtonPressed)  // Jetzt geht ein "drag"-Vorgang los
    {
      this.oldE = e;
    }
    else
    {
      int oldX = oldE.getX(); // Koordinaten relativ zum vorherigen Punkt
      int oldY = oldE.getY();
      int deltaX = e.getX() - oldE.getX();
      int deltaY = e.getY() - oldE.getY();
      double mouseXFactor = 180 / (double)width;
      double mouseYFactor = 180 / (double)height;
			this.worldTransform.rotateX(-((double)deltaY) * mouseYFactor);
			this.worldTransform.rotateZ(-((double)deltaX) * mouseXFactor);

      this.oldE = e;
		}
  }
}
