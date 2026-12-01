"""Plotly figures for Math 124, Chapter 7. Run this file to refresh the figures."""
from pathlib import Path
import html
import numpy as np
import plotly.graph_objects as go
from IPython.display import Image, display
from least_squares_projection import projection

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parent / 'assets'
BLUE, ORANGE, PINK = '#3d81f6', 'orange', '#d81a60'
FONT = 'Palatino, Palatino Linotype, Georgia, serif'
T = np.array([3., 2., 7., 6.])
B = np.array([5., 2., 7., 8.])
A = np.column_stack([np.ones(len(T)), T])
XSTAR = np.linalg.lstsq(A, B, rcond=None)[0]
P = A @ XSTAR


def style(fig, width=1000, height=550):
    fig.update_layout(template='plotly_white', width=width, height=height,
        paper_bgcolor='white', plot_bgcolor='white',
        font=dict(family=FONT, size=20, color='#24354a'),
        margin=dict(l=75, r=30, t=35, b=65),
        legend=dict(orientation='h', x=0, y=1.12, font=dict(size=17)))
    fig.update_xaxes(gridcolor='#e5e8ed', zerolinecolor='#aeb8c6')
    fig.update_yaxes(gridcolor='#e5e8ed', zerolinecolor='#aeb8c6')
    return fig


def small_data(fitted=False, candidates=False, candidate_errors=False):
    fig = go.Figure()
    if candidates:
        xx = np.array([1., 8.])
        for intercept, slope, label, color in [(2, 1, 'y = 2 + t', BLUE), (0, 1, 'y = t', PINK)]:
            fig.add_trace(go.Scatter(x=xx, y=intercept+slope*xx, mode='lines', name=label,
                line=dict(color=color, width=3)))
    if fitted or candidate_errors:
        coeff=np.array([0.,1.]) if candidate_errors else XSTAR
        pred=A@coeff
        xx = np.array([1., 8.])
        fig.add_trace(go.Scatter(x=xx, y=coeff[0]+coeff[1]*xx, mode='lines',
            name='Candidate line: y = t' if candidate_errors else 'Fitted line: y = 1 + t', line=dict(color=BLUE, width=3)))
        for i in range(len(T)):
            fig.add_trace(go.Scatter(x=[T[i], T[i]], y=[pred[i], B[i]], mode='lines',
                name='Vertical error', showlegend=i==0,
                line=dict(color=PINK, width=4, dash='dash')))
        fig.add_trace(go.Scatter(x=T, y=pred, mode='markers', name='Predictions',
            marker=dict(color=BLUE, size=17, symbol='circle-open', line=dict(width=2))))
    fig.add_trace(go.Scatter(x=T, y=B, mode='markers', name='Observations',
        marker=dict(color=ORANGE if fitted or candidates or candidate_errors else BLUE, size=20,
                    line=dict(color='white', width=1.5))))
    style(fig, 800, 700)
    fig.update_layout(showlegend=fitted or candidates or candidate_errors)
    fig.update_xaxes(title='Input, t', range=[1,9], dtick=1, constrain='domain')
    fig.update_yaxes(title='Observed value, y', range=[1,9], dtick=1,
                     scaleanchor='x', scaleratio=1, constrain='domain')
    return fig


def worksheet_scatter():
    """Larger labels and points for the printed Lecture 22 worksheet."""
    fig = small_data()
    fig.update_layout(width=700, height=700, font=dict(size=30),
                      margin=dict(l=110, r=25, t=25, b=110))
    fig.update_xaxes(title=dict(text='Input, t', font=dict(size=30), standoff=16),
                     tickfont=dict(size=27), range=[1,9], dtick=1, gridcolor='#cdd5e0',
                     gridwidth=1, zerolinecolor='#cdd5e0', zerolinewidth=1)
    fig.update_yaxes(title=dict(text='Observed value, y', font=dict(size=30), standoff=18),
                     tickfont=dict(size=27), range=[1,9], dtick=1, gridcolor='#cdd5e0',
                     gridwidth=1, zerolinecolor='#cdd5e0', zerolinewidth=1)
    fig.update_traces(marker=dict(size=23, line=dict(color='white', width=1.5)))
    return fig


def phone_data():
    """Simulated teaching data, not measurements of a real device."""
    data = np.genfromtxt(HERE/'phone-battery.csv', delimiter=',', names=True)
    return data['brightness_percent'], data['streaming_minutes'], data['battery_used_pp']


def phone(fitted=False):
    s, t, b = phone_data()
    fig = go.Figure(go.Scatter3d(x=s, y=t, z=b, mode='markers', name='Simulated observations',
        marker=dict(color=BLUE, size=4.5, opacity=.85),
        hovertemplate='Brightness: %{x}%<br>Streaming: %{y} min<br>Battery used: %{z:.1f} pp<extra></extra>'))
    if fitted:
        design = np.column_stack([np.ones(len(s)), s, t])
        coefficients = np.linalg.lstsq(design, b, rcond=None)[0]
        intercept, brightness_slope, streaming_slope = coefficients
        brightness = np.array([s.min(), s.max(), s.max(), s.min()])
        streaming = np.array([t.min(), t.min(), t.max(), t.max()])
        fig.add_trace(go.Mesh3d(x=brightness, y=streaming,
            z=intercept + brightness_slope*brightness + streaming_slope*streaming,
            i=[0,0], j=[1,2], k=[2,3], color=ORANGE, opacity=.42,
            name='Plane of best fit', showlegend=True, hoverinfo='skip',
            lighting=dict(ambient=1, diffuse=0, specular=0)))
        trial = 3
        prediction = design[trial] @ coefficients
        fig.add_trace(go.Scatter3d(x=[s[trial]]*2, y=[t[trial]]*2,
            z=[prediction, b[trial]], mode='lines+markers+text', name='Trial 4 error',
            text=['', 'Trial 4'], textposition='top center', textfont=dict(size=14, color='#182633'),
            line=dict(color='#233547', width=9), marker=dict(color='#233547', size=5),
            hovertext=['Predicted battery use', 'Observed battery use'],
            hovertemplate='Trial 4<br>%{hovertext}: %{z:.2f} pp<extra></extra>'))
    style(fig,1050,650)
    axis=dict(showbackground=True,backgroundcolor='white',gridcolor='#e3e6ec',
              zerolinecolor='#b0bac7',tickfont=dict(size=16))
    fig.update_layout(margin=dict(l=0,r=0,b=0,t=30),
        legend=dict(x=.02,y=1.02,font=dict(size=17)),
        scene=dict(
            xaxis=dict(**axis,title='Brightness (%)',range=[0,105],dtick=20),
            yaxis=dict(**axis,title='Streaming (minutes)',range=[-3,63],dtick=15),
            zaxis=dict(**axis,title='Battery used (pp)',range=[0,18],dtick=3),
            aspectmode='manual',aspectratio=dict(x=1,y=1,z=.9),
            camera=dict(eye=dict(x=1.5,y=-1.65,z=1.0))),
        uirevision='phone-camera')
    return fig


def show_png(name):
    display(Image(filename=str(ASSETS/(name+'.png'))))


def show_projection():
    doc=projection_html()
    display({'text/html':'<iframe title="Rotate the column-space projection" srcdoc="'+html.escape(doc,quote=True)+'" style="width:100%;height:560px;border:0;display:block"></iframe>'},raw=True)


def show_phone(fitted=False):
    title = 'Phone battery use and the plane of best fit' if fitted else 'Phone battery data in three dimensions'
    doc = html.escape(phone_html(fitted=fitted), quote=True)
    display({'text/html': f'<iframe title="{title}" srcdoc="{doc}" '
             'style="width:100%;height:560px;border:0;display:block"></iframe>'}, raw=True)


def phone_html(fitted=False):
    fig = phone(fitted=fitted)
    fig.update_layout(width=None,height=540,autosize=True)
    return interactive_html(fig,540,"""
let compactPhonePlot;
new ResizeObserver(()=>{
  const compact=host.clientWidth<500;
  if(compact===compactPhonePlot)return;
  compactPhonePlot=compact;
  const changes={
    'height':compact?360:540,
    'scene.camera':{eye:compact?{x:1.8,y:-2,z:1.2}:{x:1.5,y:-1.65,z:1.0}},
    'legend.font.size':compact?11:17,
    'legend.y':compact?1.1:1.02,
    'margin':compact?{l:0,r:0,t:45,b:0}:{l:0,r:0,t:30,b:0},
    'scene.xaxis.title.text':compact?'s (%)':'Brightness (%)',
    'scene.yaxis.title.text':compact?'t (minutes)':'Streaming (minutes)',
    'scene.zaxis.title.text':compact?'y (pp)':'Battery used (pp)'
  };
  for(const axis of ['xaxis','yaxis','zaxis']){
    changes['scene.'+axis+'.title.font.size']=compact?13:20;
    changes['scene.'+axis+'.tickfont.size']=compact?11:16;
  }
  Plotly.relayout(host,changes);
  try{if(window.frameElement)window.frameElement.style.height=compact?'380px':'560px';}catch(e){}
}).observe(host);
""")


def projection_html():
    fig=projection()
    fig.update_layout(width=None,height=540,autosize=True)
    return interactive_html(fig,540)


def interactive_html(fig,height,extra_script=''):
    return fig.to_html(full_html=True,include_plotlyjs=True,default_width='100%',
        default_height=str(height)+'px',config={'displaylogo':False,'responsive':True},
        post_script="""window.plotReady=true;
const host=document.getElementById('{plot_id}');
new IntersectionObserver(entries=>{
  if(entries.some(e=>e.isIntersecting)){
    Plotly.redraw(host).then(()=>{window.plotVisibleRenders=(window.plotVisibleRenders||0)+1;});
  }
},{threshold:0.01}).observe(host);"""+extra_script)


def render_all():
    ASSETS.mkdir(exist_ok=True)
    figs={'small-data-scatter':small_data(), 'candidate-lines':small_data(candidates=True), 'candidate-errors':small_data(candidate_errors=True),
          'line-error-comparison':line_error_comparison(),
          'small-data-fit':small_data(fitted=True),'column-space-projection':projection(),
          'phone-raw':phone(),'phone-fit':phone(fitted=True)}
    for name,fig in figs.items():
        fig.write_image(str(ASSETS/(name+'.png')),scale=1.6)
    (ASSETS/'column-space-projection.html').write_text(projection_html())
    (ASSETS/'phone-battery.html').write_text(phone_html())
    (ASSETS/'phone-battery-fit.html').write_text(phone_html(fitted=True))


def show_squared_error_explorer():
    """Link the data plot to the squared-error surface for the same line."""
    from plotly.offline import get_plotlyjs
    doc = (HERE / 'least-squares-explorer.html').read_text().replace(
        '<script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>',
        '<script>' + get_plotlyjs() + '</script>')
    display({
        'text/html': '<iframe title="Explore the squared error of a line" '
        'style="width:100%;height:440px;border:0;display:block" '
        'srcdoc="' + html.escape(doc, quote=True) + '" '
        'onload="const f=this;const b=f.contentDocument.body;'
        'new ResizeObserver(()=>f.style.height=(b.getBoundingClientRect().height+8)+\'px\').observe(b)">'
        '</iframe>'
    }, raw=True)


def line_error_comparison():
    from plotly.subplots import make_subplots

    fig = make_subplots(rows=1, cols=2, horizontal_spacing=.12)
    for col, (c, m) in enumerate([(8, -1), (1, 1)], start=1):
        pred = c + m*T
        xx = np.array([1.5, 7.5])
        def trace(x, y, **kwargs):
            fig.add_trace(go.Scatter(x=x, y=y, **kwargs), row=1, col=col)
        trace(xx, c + m*xx, mode='lines', line=dict(color=BLUE, width=3))
        for t, actual, yhat in zip(T, B, pred):
            trace([t, t], [yhat, actual], mode='lines', line=dict(color='#58677a', width=3, dash='dash'))
        trace(T, pred, mode='markers', marker=dict(color=BLUE, size=11, symbol='circle-open'))
        trace(T, B, mode='markers', marker=dict(color=ORANGE, size=12))
        center = .22 if col == 1 else .78
        annotation = dict(x=center, xref='paper', yref='paper', showarrow=False, xanchor='center')
        fig.add_annotation(**annotation, y=1.15, text=('y = 8 − t' if col == 1 else 'y = 1 + t'),
                           font=dict(size=24,color='#24354a'))
        values = [str(int(value)).replace('-', '−') for value in B-pred]
        for i, value in enumerate(values):
            fig.add_annotation(**annotation, y=-.25-.075*i, yanchor='middle', text=value,
                               font=dict(size=19, family=FONT, color='#24354a'))
        for direction in (-1, 1):
            x = center + direction*.027
            fig.add_shape(type='path', xref='paper', yref='paper',
                          path=f'M {x-direction*.008},-.215 H {x} V -.515 H {x-direction*.008}',
                          line=dict(color='#24354a', width=1.6))
        fig.add_annotation(x=center-.04, y=-.365, xref='paper', yref='paper', text='<i>r</i> =',
                           xanchor='right', yanchor='middle', showarrow=False, font=dict(size=21,color='#24354a'))
    style(fig, 880, 545)
    fig.update_layout(showlegend=False,margin=dict(l=58,r=20,t=50,b=188))
    fig.update_xaxes(title='Input, t',range=[1,8],dtick=1)
    fig.update_yaxes(title='Output, y',range=[0,9],dtick=1)
    return fig


def polynomial_document():
    import json
    from plotly.offline import get_plotlyjs

    hours = np.arange(-5, 7)
    orders = np.array([20, 37, 50, 32, 27, 54, 60, 38, 29, 40, 32, 20])
    grid = np.linspace(hours[0], hours[-1], 221)
    columns = ['1', 't', 't²', 't³', 't⁴', 't⁵', 't⁶', 't⁷', 't⁸']
    fits = []
    for degree in range(len(columns)):
        design = np.polynomial.polynomial.polyvander(hours, degree).astype(int)
        # Fit on a scaled interval, then express the answer in powers of the original input.
        model = np.polynomial.Polynomial.fit(hours, orders, degree)
        predicted = model(hours)
        terms = []
        for power, coefficient in enumerate(model.convert().coef):
            term = f'{abs(coefficient):.3g}'
            if power:
                term += columns[power]
            sign = (' − ' if terms else '−') if coefficient < 0 else (' + ' if terms else '')
            terms.append(sign + term)
        fits.append(dict(matrix=design.tolist(), predicted=predicted.tolist(), curve=model(grid).tolist(),
                         equation='y ≈ ' + ''.join(terms), sse=float(np.sum((orders-predicted)**2))))
    example = dict(hours=hours.tolist(), orders=orders.tolist(), grid=grid.tolist(), columns=columns, fits=fits)
    template = (HERE/'polynomial-explorer.html').read_text()
    return template.replace('/*FIT_DATA*/', json.dumps(example)).replace('/*PLOTLY_BUNDLE*/', get_plotlyjs())


def show_polynomial():
    doc = html.escape(polynomial_document(), quote=True)
    display({'text/html': '<iframe title="Explore polynomial regression" style="width:100%;height:520px;border:0" '
             'onload="const f=this;const b=f.contentDocument.body;new ResizeObserver(()=>f.style.height=(b.getBoundingClientRect().height+8)+\'px\').observe(b)" '
             'srcdoc="'+doc+'"></iframe>'}, raw=True)


if __name__ == '__main__':
    render_all()
