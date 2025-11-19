# maths_brain/topics/__init__.py
# Import every topic module
from . import fractions_addsub
from . import percent_change_basic
from . import algebra_expand_basic
from . import collect_like_terms_basic
from . import linear_equations_basic
from . import factorise_quadratic_monic
from . import quadratic_formula_basic
from . import simultaneous_linear_basic
from . import ratio_share_basic
from . import rounding_sf_dp

# Central registry the backend will use
TOPICS = {
    # ---------- Number ----------
    fractions_addsub.CODE: {
        "generator": fractions_addsub.generate,
        "solver":    fractions_addsub.solve,
        "accept":    fractions_addsub.accept,
        "hints":     fractions_addsub.hints,
        "mistakes":  fractions_addsub.common_mistakes,
        "marks":     2,
    },
    percent_change_basic.CODE: {
        "generator": percent_change_basic.generate,
        "solver":    percent_change_basic.solve,
        "accept":    percent_change_basic.accept,
        "hints":     percent_change_basic.hints,
        "mistakes":  percent_change_basic.common_mistakes,
        "marks":     2,
    },
    ratio_share_basic.CODE: {
        "generator": ratio_share_basic.generate,
        "solver":    ratio_share_basic.solve,
        "accept":    ratio_share_basic.accept,
        "hints":     ratio_share_basic.hints,
        "mistakes":  ratio_share_basic.common_mistakes,
        "marks":     3,
    },
    rounding_sf_dp.CODE: {
        "generator": rounding_sf_dp.generate,
        "solver":    rounding_sf_dp.solve,
        "accept":    rounding_sf_dp.accept,
        "hints":     rounding_sf_dp.hints,
        "mistakes":  rounding_sf_dp.common_mistakes,
        "marks":     1,
    },

    # ---------- Algebra ----------
    # NOTE: algebra_expand_basic uses 'generator' (not 'generate')
    algebra_expand_basic.CODE: {
        "generator": algebra_expand_basic.generator,
        "solver":    algebra_expand_basic.solver,
        "accept":    algebra_expand_basic.accept,
        "hints":     algebra_expand_basic.hints,
        "mistakes":  algebra_expand_basic.common_mistakes,
        "marks":     2,
    },
    collect_like_terms_basic.CODE: {
        "generator": collect_like_terms_basic.generate,
        "solver":    collect_like_terms_basic.solve,
        "accept":    collect_like_terms_basic.accept,
        "hints":     collect_like_terms_basic.hints,
        "mistakes":  collect_like_terms_basic.common_mistakes,
        "marks":     2,
    },
    linear_equations_basic.CODE: {
        "generator": linear_equations_basic.generate,
        "solver":    linear_equations_basic.solve,
        "accept":    linear_equations_basic.accept,
        "hints":     linear_equations_basic.hints,
        "mistakes":  linear_equations_basic.common_mistakes,
        "marks":     2,
    },
    factorise_quadratic_monic.CODE: {
        "generator": factorise_quadratic_monic.generate,
        "solver":    factorise_quadratic_monic.solve,
        "accept":    factorise_quadratic_monic.accept,
        "hints":     factorise_quadratic_monic.hints,
        "mistakes":  factorise_quadratic_monic.common_mistakes,
        "marks":     3,
    },
    quadratic_formula_basic.CODE: {
        "generator": quadratic_formula_basic.generate,
        "solver":    quadratic_formula_basic.solve,
        "accept":    quadratic_formula_basic.accept,
        "hints":     quadratic_formula_basic.hints,
        "mistakes":  quadratic_formula_basic.common_mistakes,
        "marks":     3,
    },
    simultaneous_linear_basic.CODE: {
        "generator": simultaneous_linear_basic.generate,
        "solver":    simultaneous_linear_basic.solve,
        "accept":    simultaneous_linear_basic.accept,
        "hints":     simultaneous_linear_basic.hints,
        "mistakes":  simultaneous_linear_basic.common_mistakes,
        "marks":     4,
    },
}

__all__ = ["TOPICS"]



